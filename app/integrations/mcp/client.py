"""Connect through the official MCP SDK; authorize every call before invocation."""

from __future__ import annotations

import asyncio
from collections.abc import Mapping
from contextlib import AsyncExitStack
from datetime import timedelta
from hashlib import sha256
from ipaddress import ip_address
import json
import os
import re
from typing import Self
from urllib.parse import unquote

import httpx
from jsonschema import Draft202012Validator
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client
from pydantic import JsonValue, SecretStr, TypeAdapter

from app.integrations.mcp.contracts import (
    AdminCommand,
    CredentialResolver,
    DiscoveredTool,
    IntegrationError,
    MCPServerConfig,
    SessionFactory,
    SessionPort,
    ToolEnvelope,
)

JSON_OBJECT = TypeAdapter(dict[str, JsonValue])


def environment_credential(name: str) -> SecretStr:
    """Resolve a named credential only at connection time; never persist its value."""
    value = os.environ.get(name)
    if not value:
        raise IntegrationError("invalid_config")
    return SecretStr(value)


def _bounded_json(value: object, limit: int, invalid_code: str) -> None:
    # Bound work before serialization/validation, including literal enum/const
    # values. These limits are independent of a remote schema's own promises.
    pending: list[tuple[object, int]] = [(value, 0)]
    nodes = 0
    characters = 0
    while pending:
        item, depth = pending.pop()
        nodes += 1
        if nodes > 1024 or depth > 32:
            raise IntegrationError("limit_exceeded")
        if isinstance(item, dict):
            if len(item) > 128 or any(not isinstance(key, str) for key in item):
                raise IntegrationError("limit_exceeded")
            characters += sum(len(key) for key in item)
            pending.extend((child, depth + 1) for child in item.values())
        elif isinstance(item, list):
            if len(item) > 128:
                raise IntegrationError("limit_exceeded")
            pending.extend((child, depth + 1) for child in item)
        elif isinstance(item, str):
            characters += len(item)
        elif item is not None and not isinstance(item, (bool, int, float)):
            raise IntegrationError(invalid_code)
        if characters > min(limit, 128 * 1024):
            raise IntegrationError("limit_exceeded")


def _encoded(
    value: object, limit: int, *, invalid_code: str = "invalid_output"
) -> bytes:
    _bounded_json(value, limit, invalid_code)
    try:
        encoded = json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    except ValueError, TypeError, RecursionError:
        raise IntegrationError(invalid_code) from None
    if len(encoded) > limit:
        raise IntegrationError("limit_exceeded")
    return encoded


def _check_schema(schema: dict[str, JsonValue]) -> None:
    # Schema maps contain user-defined names. Literal const/default/enum payloads
    # are data, not schemas. Inspect only actual JSON-Schema positions, then ask
    # the upstream validator to check the complete root exactly once.
    schema_maps = {"properties", "$defs", "definitions", "dependentSchemas"}
    schema_lists = {"allOf", "anyOf", "oneOf", "prefixItems"}
    schema_values = {
        "items",
        "additionalProperties",
        "contains",
        "not",
        "if",
        "then",
        "else",
        "propertyNames",
        "unevaluatedProperties",
        "unevaluatedItems",
        "contentSchema",
    }
    unsupported = {
        "pattern",
        "patternProperties",
        "$dynamicRef",
        "$recursiveRef",
        "$id",
        "$anchor",
        "$dynamicAnchor",
        "dependencies",
        "additionalItems",
    }
    expanded_nodes = 0

    def reference_target(reference: JsonValue) -> JsonValue:
        if not isinstance(reference, str) or not reference.startswith("#/"):
            raise IntegrationError("invalid_output")
        target: JsonValue = schema
        for segment in unquote(reference[2:]).split("/"):
            segment = segment.replace("~1", "/").replace("~0", "~")
            if not isinstance(target, dict) or segment not in target:
                raise IntegrationError("invalid_output")
            target = target[segment]
        return target

    def walk(node: JsonValue, ancestors: frozenset[int], depth: int) -> None:
        nonlocal expanded_nodes
        expanded_nodes += 1
        if expanded_nodes > 128 or depth > 24:
            raise IntegrationError("limit_exceeded")
        if isinstance(node, bool):
            return
        if not isinstance(node, dict) or id(node) in ancestors:
            raise IntegrationError("invalid_output")
        active = ancestors | {id(node)}
        if unsupported.intersection(node) or node.get("uniqueItems") is True:
            raise IntegrationError("invalid_output")
        if "$ref" in node:
            walk(reference_target(node["$ref"]), active, depth + 1)
        for key, value in node.items():
            if key in schema_maps and isinstance(value, dict):
                for child in value.values():
                    walk(child, active, depth + 1)
            elif key in schema_lists and isinstance(value, list):
                if len(value) > 8:
                    raise IntegrationError("limit_exceeded")
                for child in value:
                    walk(child, active, depth + 1)
            elif key in schema_values:
                walk(value, active, depth + 1)
        enum_values = node.get("enum")
        if isinstance(enum_values, list) and len(enum_values) > 64:
            raise IntegrationError("limit_exceeded")

    walk(schema, frozenset(), 0)
    try:
        Draft202012Validator.check_schema(schema)
    except Exception:
        raise IntegrationError("invalid_output") from None


def _validate(schema: dict[str, JsonValue], value: JsonValue, code: str) -> None:
    try:
        Draft202012Validator(schema).validate(value)
    except Exception:
        raise IntegrationError(code) from None


class MCPClient:
    """Manage one SDK session with default-deny calls and schema snapshots.

    Enter and exit from the same owning async task. This is a connector, not a
    sandbox: administrators select trusted server processes and provide resource
    isolation. Payload quotas bound application results, not child-process RAM.
    """

    def __init__(
        self,
        config: MCPServerConfig,
        *,
        command_profiles: Mapping[str, AdminCommand] | None = None,
        approved_tools: Mapping[str, str] | None = None,
        credential_resolver: CredentialResolver = environment_credential,
        allowed_http_hosts: frozenset[str] = frozenset(),
        allow_loopback_http: bool = False,
        session_factory: SessionFactory | None = None,
    ) -> None:
        self.config = config
        self.command_profiles = dict(command_profiles or {})
        self.approved_tools = dict(approved_tools or {})
        self.credential_resolver = credential_resolver
        self.allowed_http_hosts = allowed_http_hosts
        self._allow_loopback_http = allow_loopback_http
        self._session_factory = session_factory
        self._task: asyncio.Task[None] | None = None
        self._ready = asyncio.Event()
        self._stop = asyncio.Event()
        self._failure: str | None = None
        self._session: SessionPort | None = None
        self._transport_failed = False
        self.protocol_version: str | None = None
        self.server_capabilities: types.ServerCapabilities | None = None
        if config.enabled:
            self._validate_configuration()

    def _validate_configuration(self) -> None:
        if self.config.transport == "stdio":
            command = self.command_profiles.get(self.config.stdio_profile or "")
            if (
                command is None
                or not command.executable.is_absolute()
                or not command.executable.is_file()
                or not os.access(command.executable, os.X_OK)
            ):
                raise IntegrationError("invalid_config")
            return
        url = self.config.url
        if url is None:
            raise IntegrationError("invalid_config")
        host = url.host or ""
        try:
            local = ip_address(host.strip("[]")).is_loopback
        except ValueError:
            local = False
        local_exception = self._allow_loopback_http and local and url.scheme == "http"
        if not local_exception and (
            url.scheme != "https" or host not in self.allowed_http_hosts
        ):
            raise IntegrationError("invalid_config")

    async def _connect(self, stack: AsyncExitStack) -> SessionPort:
        timeout = timedelta(seconds=self.config.timeout_seconds * 2 + 1)
        if self.config.transport == "stdio":
            command = self.command_profiles[self.config.stdio_profile or ""]
            read, write = await stack.enter_async_context(
                stdio_client(
                    StdioServerParameters(
                        command=str(command.executable),
                        args=list(command.arguments),
                        env={},
                    )
                )
            )
        else:
            headers = {}
            if self.config.token_env:
                token = self.credential_resolver(
                    self.config.token_env
                ).get_secret_value()
                headers = {"Authorization": "Bearer " + token}
            http_client = await stack.enter_async_context(
                httpx.AsyncClient(
                    headers=headers,
                    timeout=httpx.Timeout(self.config.timeout_seconds * 2 + 1),
                    follow_redirects=False,
                    trust_env=False,
                )
            )
            read, write, _ = await stack.enter_async_context(
                streamable_http_client(str(self.config.url), http_client=http_client)
            )
        session = await stack.enter_async_context(
            ClientSession(read, write, read_timeout_seconds=timeout)
        )
        return session

    async def _own_session(self) -> None:
        # The SDK uses AnyIO cancel scopes. A dedicated owning task ensures a
        # transport failure cancels its session, never the caller's workflow.
        try:
            async with AsyncExitStack() as stack:
                async with asyncio.timeout(self.config.timeout_seconds):
                    self._session = await (
                        self._session_factory(stack)
                        if self._session_factory
                        else self._connect(stack)
                    )
                    initialized = await self._session.initialize()
                    self.protocol_version = str(initialized.protocolVersion)
                    self.server_capabilities = initialized.capabilities
                self._ready.set()
                await self._stop.wait()
        except BaseException as error:
            self._failure = (
                "timeout" if isinstance(error, TimeoutError) else "connection_failed"
            )
        finally:
            self._session = None
            self._ready.set()

    async def _shutdown(self) -> None:
        task, self._task = self._task, None
        if task is None:
            return
        self._stop.set()
        try:
            await asyncio.wait_for(
                asyncio.shield(task), self.config.timeout_seconds + 3
            )
        except TimeoutError:
            task.cancel()
            await task
            self._failure = "timeout"

    async def __aenter__(self) -> Self:
        """Initialize explicitly enabled connections in an owned SDK session task."""
        if not self.config.enabled:
            raise IntegrationError("disabled")
        if self._task is not None:
            raise IntegrationError("invalid_config")
        self._ready = asyncio.Event()
        self._stop = asyncio.Event()
        self._failure = None
        self._transport_failed = False
        self._task = asyncio.create_task(self._own_session())
        try:
            async with asyncio.timeout(self.config.timeout_seconds + 1):
                await self._ready.wait()
            if self._failure or self._session is None:
                raise IntegrationError(self._failure or "connection_failed")
            return self
        except BaseException as error:
            await self._shutdown()
            if isinstance(error, asyncio.CancelledError):
                raise
            if isinstance(error, IntegrationError):
                raise
            raise IntegrationError(
                "timeout" if isinstance(error, TimeoutError) else "connection_failed"
            ) from None

    async def __aexit__(self, *exception: object) -> None:
        """Close SDK sessions, HTTP clients, and owned stdio processes safely."""
        await self._shutdown()
        if self._failure and not self._transport_failed and not any(exception):
            raise IntegrationError(self._failure) from None

    def _connected(self) -> SessionPort:
        if self._session is None:
            raise IntegrationError(self._failure or "not_connected")
        return self._session

    async def discover(self) -> list[DiscoveredTool]:
        """Return bounded, collision-free metadata without approving any tool."""
        session = self._connected()
        descriptors: list[DiscoveredTool] = []
        names: set[str] = set()
        cursors: set[str] = set()
        cursor = None
        try:
            async with asyncio.timeout(self.config.timeout_seconds):
                while True:
                    page = await session.list_tools(cursor)
                    for tool in page.tools:
                        if (
                            not re.fullmatch(r"[A-Za-z0-9_.-]{1,128}", tool.name)
                            or tool.name in names
                        ):
                            raise IntegrationError("invalid_output")
                        names.add(tool.name)
                        if len(names) > self.config.max_tools:
                            raise IntegrationError("limit_exceeded")
                        descriptor = tool.model_dump(
                            mode="json", by_alias=True, exclude_none=True
                        )
                        digest = sha256(
                            _encoded(descriptor, self.config.max_payload_bytes)
                        ).hexdigest()
                        input_schema = JSON_OBJECT.validate_python(tool.inputSchema)
                        output_schema = (
                            JSON_OBJECT.validate_python(tool.outputSchema)
                            if tool.outputSchema is not None
                            else None
                        )
                        _check_schema(input_schema)
                        if output_schema is not None:
                            _check_schema(output_schema)
                        descriptors.append(
                            DiscoveredTool(
                                id=self.config.id + "." + tool.name,
                                server_id=self.config.id,
                                remote_name=tool.name,
                                description=tool.description,
                                version=self.config.version,
                                input_schema=input_schema,
                                output_schema=output_schema,
                                schema_hash=digest,
                            )
                        )
                    cursor = page.nextCursor
                    if cursor is None:
                        return descriptors
                    if cursor in cursors or len(cursors) >= self.config.max_tools:
                        raise IntegrationError("limit_exceeded")
                    cursors.add(cursor)
        except IntegrationError:
            raise
        except asyncio.CancelledError:
            raise
        except Exception as error:
            self._transport_failed = True
            raise IntegrationError(
                "timeout" if isinstance(error, TimeoutError) else "connection_failed"
            ) from None

    async def call(self, tool_id: str, arguments: dict[str, JsonValue]) -> ToolEnvelope:
        """Recheck approval/schema, validate data, invoke once, and sanitize failures."""
        session = self._connected()
        approved_hash = self.approved_tools.get(tool_id)
        if approved_hash is None:
            raise IntegrationError("unapproved")
        tools = {tool.id: tool for tool in await self.discover()}
        descriptor = tools.get(tool_id)
        if descriptor is None or descriptor.schema_hash != approved_hash:
            raise IntegrationError("schema_changed")
        _encoded(arguments, self.config.max_payload_bytes, invalid_code="invalid_input")
        _validate(descriptor.input_schema, arguments, "invalid_input")
        try:
            async with asyncio.timeout(self.config.timeout_seconds):
                result = await session.call_tool(descriptor.remote_name, arguments)
            data = result.model_dump(mode="json", by_alias=True, exclude_none=True)
            _encoded(data, self.config.max_payload_bytes)
            if result.isError:
                return ToolEnvelope(
                    tool_id=tool_id,
                    content=[
                        {"type": "text", "text": "Remote tool reported an error."}
                    ],
                    is_error=True,
                    error_code="remote_error",
                )
            structured = (
                JSON_OBJECT.validate_python(result.structuredContent)
                if result.structuredContent is not None
                else None
            )
            if descriptor.output_schema is not None:
                _validate(descriptor.output_schema, structured, "invalid_output")
            return ToolEnvelope(
                tool_id=tool_id,
                content=[
                    JSON_OBJECT.validate_python(
                        item.model_dump(mode="json", by_alias=True, exclude_none=True)
                    )
                    for item in result.content
                ],
                structured_content=structured,
            )
        except IntegrationError:
            raise
        except asyncio.CancelledError:
            raise
        except Exception as error:
            self._transport_failed = True
            raise IntegrationError(
                "timeout" if isinstance(error, TimeoutError) else "connection_failed"
            ) from None
