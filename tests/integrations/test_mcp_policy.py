"""Verify MCP policy decisions before a remote tool can execute."""

import asyncio
from contextlib import AsyncExitStack
from collections.abc import Mapping
from typing import Any

import pytest
from mcp import types
from pydantic import HttpUrl, ValidationError

from app.integrations.mcp.client import MCPClient
from app.integrations.mcp.contracts import (
    IntegrationError,
    MCPServerConfig,
    SessionPort,
)


class FakeSession:
    """Keep protocol responses deterministic while recording actual invocations."""

    def __init__(self) -> None:
        self.input_schema: dict[str, Any] = {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
            "additionalProperties": False,
        }
        self.output_schema: dict[str, Any] | None = {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        }
        self.calls = 0
        self.result = types.CallToolResult(
            content=[types.TextContent(type="text", text="hello")],
            structuredContent={"text": "hello"},
        )

    async def initialize(self) -> types.InitializeResult:
        """Advertise only the synthetic tools capability."""
        return types.InitializeResult(
            protocolVersion=types.LATEST_PROTOCOL_VERSION,
            capabilities=types.ServerCapabilities(tools=types.ToolsCapability()),
            serverInfo=types.Implementation(name="fake", version="1.0.0"),
        )

    async def list_tools(self, cursor: str | None = None) -> types.ListToolsResult:
        """Return a descriptor that tests can change between discovery and call."""
        return types.ListToolsResult(
            tools=[
                types.Tool(
                    name="echo",
                    description="Synthetic echo",
                    inputSchema=self.input_schema,
                    outputSchema=self.output_schema,
                )
            ]
        )

    async def call_tool(
        self, name: str, arguments: dict[str, Any] | None = None
    ) -> types.CallToolResult:
        """Record whether policy permitted the invocation."""
        self.calls += 1
        return self.result


def client(
    session: FakeSession,
    *,
    approved: Mapping[str, str] | None = None,
    server_id: str = "fixture",
) -> MCPClient:
    """Use a synthetic SDK bridge, with no network or model requests."""

    async def connect(stack: AsyncExitStack) -> SessionPort:
        return session

    return MCPClient(
        MCPServerConfig(
            id=server_id,
            transport="http",
            url=HttpUrl("https://mcp.example/mcp"),
            enabled=True,
        ),
        allowed_http_hosts=frozenset({"mcp.example"}),
        approved_tools=approved or {},
        session_factory=connect,
    )


def test_discovery_is_namespaced_and_does_not_approve_calls() -> None:
    """Seeing a tool never permits it to execute."""

    async def scenario() -> None:
        session = FakeSession()
        async with client(session) as connection:
            descriptors = await connection.discover()
            assert descriptors[0].id == "fixture.echo"
            assert len(descriptors[0].schema_hash) == 64
            with pytest.raises(IntegrationError) as failure:
                await connection.call("fixture.echo", {"text": "hello"})
            assert failure.value.code == "unapproved"
            assert session.calls == 0

    asyncio.run(scenario())


def test_approved_schema_executes_and_validates_output() -> None:
    """A saved explicit approval permits a matching typed request."""

    async def scenario() -> None:
        session = FakeSession()
        async with client(session) as discovery:
            descriptor = (await discovery.discover())[0]
        async with client(
            session, approved={descriptor.id: descriptor.schema_hash}
        ) as connection:
            result = await connection.call("fixture.echo", {"text": "hello"})
            assert result.structured_content == {"text": "hello"}
            assert not result.is_error
        assert session.calls == 1

    asyncio.run(scenario())


def test_changed_schema_is_denied_before_execution() -> None:
    """A remote schema change cannot silently inherit its earlier approval."""

    async def scenario() -> None:
        session = FakeSession()
        async with client(session) as discovery:
            descriptor = (await discovery.discover())[0]
        session.input_schema = {
            "type": "object",
            "properties": {"private": {"type": "string"}},
        }
        async with client(
            session, approved={descriptor.id: descriptor.schema_hash}
        ) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.call(descriptor.id, {"private": "sensitive"})
            assert failure.value.code == "schema_changed"
            assert session.calls == 0

    asyncio.run(scenario())


def test_invalid_arguments_do_not_reach_server() -> None:
    """Validation errors reveal neither argument values nor raw schema failures."""

    async def scenario() -> None:
        session = FakeSession()
        async with client(session) as discovery:
            descriptor = (await discovery.discover())[0]
        async with client(
            session, approved={descriptor.id: descriptor.schema_hash}
        ) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.call(
                    descriptor.id, {"text": {"password": "do-not-echo"}}
                )
            assert failure.value.code == "invalid_input"
            assert "do-not-echo" not in str(failure.value)
            assert session.calls == 0

    asyncio.run(scenario())


def test_raw_stdio_commands_and_unknown_config_are_rejected() -> None:
    """Server configuration selects trusted profiles rather than executable text."""
    with pytest.raises(ValidationError):
        MCPServerConfig.model_validate(
            {
                "id": "fixture",
                "transport": "stdio",
                "enabled": True,
                "stdio_profile": "fixture",
                "command": "sh -c unexpected",
            }
        )
    with pytest.raises(IntegrationError, match="configuration"):
        MCPClient(
            MCPServerConfig(
                id="fixture", transport="stdio", enabled=True, stdio_profile="unknown"
            )
        )


def test_transport_cleanup_cannot_expose_raw_error() -> None:
    """Background transport failures become safe categories during teardown too."""

    async def scenario() -> None:
        async def connect(stack: AsyncExitStack) -> SessionPort:
            async def fail_cleanup() -> None:
                raise RuntimeError("private-transport-token")

            stack.push_async_callback(fail_cleanup)
            return FakeSession()

        connection = MCPClient(
            MCPServerConfig(
                id="fixture",
                transport="http",
                url=HttpUrl("https://mcp.example/mcp"),
                enabled=True,
            ),
            allowed_http_hosts=frozenset({"mcp.example"}),
            session_factory=connect,
        )
        with pytest.raises(IntegrationError) as failure:
            async with connection:
                pass
        assert failure.value.code == "connection_failed"
        assert "private-transport-token" not in str(failure.value)

    asyncio.run(scenario())


def test_invalid_output_and_remote_errors_do_not_leak_values() -> None:
    """Output schemas and safe error envelopes apply after approved invocation."""

    async def scenario() -> None:
        session = FakeSession()
        async with client(session) as discovery:
            descriptor = (await discovery.discover())[0]
        session.result = types.CallToolResult(
            content=[], structuredContent={"text": 42}
        )
        async with client(
            session, approved={descriptor.id: descriptor.schema_hash}
        ) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.call(descriptor.id, {"text": "example"})
            assert failure.value.code == "invalid_output"
            session.result = types.CallToolResult(
                content=[types.TextContent(type="text", text="private-server-key")],
                isError=True,
            )
            result = await connection.call(descriptor.id, {"text": "example"})
            assert result.is_error and result.error_code == "remote_error"
            assert "private-server-key" not in result.model_dump_json()

    asyncio.run(scenario())


def test_servers_without_output_schema_still_have_a_valid_envelope() -> None:
    """Lack of a schema does not pretend the tool's text has semantic validation."""

    async def scenario() -> None:
        session = FakeSession()
        session.output_schema = None
        session.result = types.CallToolResult(
            content=[types.TextContent(type="text", text="untrusted output")]
        )
        async with client(session) as discovery:
            descriptor = (await discovery.discover())[0]
        async with client(
            session, approved={descriptor.id: descriptor.schema_hash}
        ) as connection:
            result = await connection.call(descriptor.id, {"text": "example"})
            assert result.content == [{"type": "text", "text": "untrusted output"}]
            assert result.structured_content is None

    asyncio.run(scenario())


def test_duplicate_catalog_names_and_remote_schema_references_are_rejected() -> None:
    """A server cannot create ambiguous names or make validation fetch another URL."""

    class DuplicateSession(FakeSession):
        async def list_tools(self, cursor: str | None = None) -> types.ListToolsResult:
            page = await super().list_tools(cursor)
            return types.ListToolsResult(tools=page.tools * 2)

    async def scenario() -> None:
        async with client(DuplicateSession()) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.discover()
            assert failure.value.code == "invalid_output"
        session = FakeSession()
        session.input_schema = {"$ref": "https://untrusted.invalid/schema"}
        async with client(session) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.discover()
            assert failure.value.code == "invalid_output"
        assert session.calls == 0

    asyncio.run(scenario())


def test_namespaces_separate_identical_remote_names() -> None:
    """Two servers exporting echo cannot collide in a composed registry."""

    async def scenario() -> None:
        async with (
            client(FakeSession(), server_id="one") as first,
            client(FakeSession(), server_id="two") as second,
        ):
            first_tools = await first.discover()
            second_tools = await second.discover()
            assert {tool.id for tool in first_tools}.isdisjoint(
                {tool.id for tool in second_tools}
            )

    asyncio.run(scenario())


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1:1234/mcp",
        "http://localhost:1234/mcp",
        "http://169.254.169.254/mcp",
        "https://unapproved.example/mcp",
    ],
)
def test_http_endpoints_are_default_denied(url: str) -> None:
    """Endpoint selection requires trusted host approval or a numeric fixture exception."""
    with pytest.raises(IntegrationError) as failure:
        MCPClient(
            MCPServerConfig(
                id="fixture", transport="http", url=HttpUrl(url), enabled=True
            )
        )
    assert failure.value.code == "invalid_config"


@pytest.mark.parametrize(
    "url",
    [
        "http://localhost:1234/mcp",
        "http://169.254.169.254/mcp",
        "http://127.0.0.1.untrusted/mcp",
    ],
)
def test_test_exception_is_limited_to_numeric_loopback(url: str) -> None:
    """Trusted test composition cannot accidentally enable arbitrary cleartext hosts."""
    with pytest.raises(IntegrationError):
        MCPClient(
            MCPServerConfig(
                id="fixture", transport="http", url=HttpUrl(url), enabled=True
            ),
            allow_loopback_http=True,
        )


def test_discovery_and_payload_quotas_bound_application_results() -> None:
    """An oversized tool result fails explicitly rather than reaching a caller."""

    async def scenario() -> None:
        session = FakeSession()
        async with client(session) as discovery:
            descriptor = (await discovery.discover())[0]
        session.result = types.CallToolResult(
            content=[types.TextContent(type="text", text="x" * (1024 * 1024 + 1))],
            structuredContent={"text": "example"},
        )
        async with client(
            session, approved={descriptor.id: descriptor.schema_hash}
        ) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.call(descriptor.id, {"text": "example"})
            assert failure.value.code == "limit_exceeded"

    asyncio.run(scenario())


def test_non_json_arguments_fail_as_input_before_invocation() -> None:
    """JSON-compatible annotations cannot allow NaN past the public boundary."""

    async def scenario() -> None:
        session = FakeSession()
        async with client(session) as discovery:
            descriptor = (await discovery.discover())[0]
        async with client(
            session, approved={descriptor.id: descriptor.schema_hash}
        ) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.call(descriptor.id, {"text": float("nan")})
            assert failure.value.code == "invalid_input"
        assert session.calls == 0

    asyncio.run(scenario())


def test_disabled_nested_and_uninitialized_sessions_fail_safely() -> None:
    """Lifecycle misuse never opens an implicit server or damages an active owner."""

    async def scenario() -> None:
        disabled = MCPClient(
            MCPServerConfig(
                id="off", transport="http", url=HttpUrl("https://mcp.example/mcp")
            )
        )
        with pytest.raises(IntegrationError) as failure:
            async with disabled:
                pass
        assert failure.value.code == "disabled"
        with pytest.raises(IntegrationError) as failure:
            await disabled.discover()
        assert failure.value.code == "not_connected"
        connection = client(FakeSession())
        async with connection:
            with pytest.raises(IntegrationError) as failure:
                async with connection:
                    pass
            assert failure.value.code == "invalid_config"
            assert await connection.discover()

    asyncio.run(scenario())


def test_named_credentials_are_resolved_without_config_serialization(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Credential references stay separate from secret values and safe diagnostics."""
    from app.integrations.mcp.client import environment_credential

    monkeypatch.setenv("FIXTURE_MCP_CREDENTIAL", "synthetic-only-token")
    assert (
        environment_credential("FIXTURE_MCP_CREDENTIAL").get_secret_value()
        == "synthetic-only-token"
    )
    assert "synthetic-only-token" not in str(
        environment_credential("FIXTURE_MCP_CREDENTIAL")
    )
    monkeypatch.delenv("FIXTURE_MCP_CREDENTIAL")
    with pytest.raises(IntegrationError) as failure:
        environment_credential("FIXTURE_MCP_CREDENTIAL")
    assert failure.value.code == "invalid_config"


@pytest.mark.parametrize(
    "data",
    [
        {"id": "x", "transport": "stdio"},
        {"id": "x", "transport": "http", "stdio_profile": "known"},
        {"id": "x", "transport": "http", "url": "https://name:secret@mcp.example/"},
        {"id": "x", "transport": "http", "url": "https://mcp.example/?token=secret"},
        {"id": "x", "transport": "http", "url": "https://mcp.example/#secret"},
        {
            "id": "x",
            "transport": "http",
            "url": "http://127.0.0.1/mcp",
            "allow_loopback_http": True,
        },
    ],
)
def test_transport_configuration_rejects_ambiguous_or_sensitive_fields(
    data: dict[str, object],
) -> None:
    """Unsafe endpoint fields and the private fixture exception are not user config."""
    with pytest.raises(ValidationError):
        MCPServerConfig.model_validate(data)


def test_pagination_and_capability_count_limits_are_explicit() -> None:
    """A malicious catalog cannot keep pagination running indefinitely."""

    class RepeatingCursor(FakeSession):
        async def list_tools(self, cursor: str | None = None) -> types.ListToolsResult:
            return types.ListToolsResult(tools=[], nextCursor="loop")

    class TooMany(FakeSession):
        async def list_tools(self, cursor: str | None = None) -> types.ListToolsResult:
            first = (await super().list_tools(cursor)).tools[0]
            return types.ListToolsResult(
                tools=[first, first.model_copy(update={"name": "other"})]
            )

    async def scenario() -> None:
        async with client(RepeatingCursor()) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.discover()
            assert failure.value.code == "limit_exceeded"
        connection = client(TooMany())
        connection.config = connection.config.model_copy(update={"max_tools": 1})
        async with connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.discover()
            assert failure.value.code == "limit_exceeded"

    asyncio.run(scenario())


def test_malformed_and_excessively_deep_schemas_are_rejected() -> None:
    """Catalog validation is bounded before an operator can approve a schema."""

    async def scenario() -> None:
        session = FakeSession()
        session.input_schema = {"type": "not-a-json-schema-type"}
        async with client(session) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.discover()
            assert failure.value.code == "invalid_output"
        nested: dict[str, Any] = {"type": "object"}
        for index in range(35):
            nested = {"type": "object", "properties": {"nested": nested}}
        session.input_schema = nested
        async with client(session) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.discover()
            assert failure.value.code == "limit_exceeded"
        session.input_schema = {"type": "object", "allOf": [{"type": "object"}]}
        async with client(session) as connection:
            assert await connection.discover()

    asyncio.run(scenario())


def test_initialization_timeout_and_discovery_failure_are_typed() -> None:
    """Owned SDK setup and catalog failure leave no active caller connection."""

    class SlowSession(FakeSession):
        async def initialize(self) -> types.InitializeResult:
            await asyncio.sleep(1)
            return await super().initialize()

    class FailedSession(FakeSession):
        async def list_tools(self, cursor: str | None = None) -> types.ListToolsResult:
            raise RuntimeError("private-server-details")

    async def scenario() -> None:
        connection = client(SlowSession())
        connection.config = connection.config.model_copy(
            update={"timeout_seconds": 0.01}
        )
        with pytest.raises(IntegrationError) as failure:
            async with connection:
                pass
        assert failure.value.code == "timeout"
        async with client(FailedSession()) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.discover()
            assert failure.value.code == "connection_failed"
            assert "private-server-details" not in str(failure.value)

    asyncio.run(scenario())


def test_caller_cancellation_is_preserved_and_owned_session_closes() -> None:
    """Cancellation stays cancellation rather than becoming success or a retry."""

    class SlowSession(FakeSession):
        async def call_tool(
            self, name: str, arguments: dict[str, Any] | None = None
        ) -> types.CallToolResult:
            self.calls += 1
            await asyncio.sleep(10)
            return self.result

    async def scenario() -> None:
        session = SlowSession()
        async with client(session) as discovery:
            descriptor = (await discovery.discover())[0]
        async with client(
            session, approved={descriptor.id: descriptor.schema_hash}
        ) as connection:
            task = asyncio.create_task(
                connection.call(descriptor.id, {"text": "example"})
            )
            await asyncio.sleep(0.02)
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
        assert session.calls == 1
        with pytest.raises(IntegrationError):
            await connection.discover()

    asyncio.run(scenario())


def test_schema_property_names_and_literal_maps_remain_data() -> None:
    """Properties named type/pattern and const payload maps are not schema nodes."""

    async def scenario() -> None:
        session = FakeSession()
        session.input_schema = {
            "type": "object",
            "properties": {
                "type": {"type": "string"},
                "pattern": {"type": "string"},
                "payload": {"const": {"pattern": "(a+)+$", "type": "literal"}},
            },
            "required": ["type", "pattern", "payload"],
            "additionalProperties": False,
        }
        async with client(session) as discovery:
            descriptor = (await discovery.discover())[0]
        async with client(
            session, approved={descriptor.id: descriptor.schema_hash}
        ) as connection:
            result = await connection.call(
                descriptor.id,
                {
                    "type": "example",
                    "pattern": "literal data",
                    "payload": {"pattern": "(a+)+$", "type": "literal"},
                },
            )
            assert result.structured_content == {"text": "hello"}
        assert session.calls == 1

    asyncio.run(scenario())


@pytest.mark.parametrize(
    "schema",
    [
        {
            "type": "object",
            "properties": {"text": {"type": "string", "pattern": "(a+)+$"}},
        },
        {"type": "object", "patternProperties": {"(a+)+$": {"type": "string"}}},
        {
            "type": "object",
            "properties": {"rows": {"type": "array", "uniqueItems": True}},
        },
    ],
)
def test_expensive_remote_schema_keywords_are_rejected_before_approval(
    schema: dict[str, Any],
) -> None:
    """V1 rejects regex/expensive schema behavior before synchronous validation."""

    async def scenario() -> None:
        session = FakeSession()
        session.input_schema = schema
        async with client(session) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.discover()
            assert failure.value.code == "invalid_output"
        assert session.calls == 0

    asyncio.run(scenario())


def test_local_schema_refs_and_keyword_named_definitions_validate_correctly() -> None:
    """Safe local refs preserve property-map semantics without loading remote data."""

    async def scenario() -> None:
        session = FakeSession()
        session.input_schema = {
            "type": "object",
            "$defs": {"type": {"type": "string"}},
            "properties": {"value": {"$ref": "#/$defs/type"}},
            "required": ["value"],
        }
        async with client(session) as discovery:
            descriptor = (await discovery.discover())[0]
        async with client(
            session, approved={descriptor.id: descriptor.schema_hash}
        ) as connection:
            await connection.call(descriptor.id, {"value": "valid data"})
        assert session.calls == 1

    asyncio.run(scenario())


@pytest.mark.parametrize(
    "schema",
    [
        {
            "type": "object",
            "$defs": {"loop": {"$ref": "#/$defs/loop"}},
            "properties": {"value": {"$ref": "#/$defs/loop"}},
        },
        {"type": "object", "properties": {"value": {"$ref": "#/missing"}}},
        {"type": "object", "properties": {"value": {"$ref": "#anchor"}}},
        {"type": "object", "$id": "https://untrusted.invalid/schema"},
        {"type": "object", "properties": {"value": {"$dynamicRef": "#node"}}},
    ],
)
def test_recursive_or_unsupported_reference_semantics_are_not_approved(
    schema: dict[str, Any],
) -> None:
    """V1 supports bounded local JSON-pointer refs, not recursive/dynamic namespaces."""

    async def scenario() -> None:
        session = FakeSession()
        session.input_schema = schema
        async with client(session) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.discover()
            assert failure.value.code == "invalid_output"
        assert session.calls == 0

    asyncio.run(scenario())


def test_schema_branch_enum_and_argument_work_limits_are_explicit() -> None:
    """Approval cannot opt into unbounded schema branching or literal/input work."""

    async def scenario() -> None:
        schemas: list[dict[str, Any]] = [
            {"type": "object", "allOf": [{"type": "object"}] * 9},
            {"type": "object", "properties": {"value": {"enum": list(range(65))}}},
        ]
        for schema in schemas:
            session = FakeSession()
            session.input_schema = schema
            async with client(session) as connection:
                with pytest.raises(IntegrationError) as failure:
                    await connection.discover()
                assert failure.value.code == "limit_exceeded"
            assert session.calls == 0
        session = FakeSession()
        async with client(session) as discovery:
            descriptor = (await discovery.discover())[0]
        async with client(
            session, approved={descriptor.id: descriptor.schema_hash}
        ) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.call(descriptor.id, {"text": ["x"] * 129})
            assert failure.value.code == "limit_exceeded"
        assert session.calls == 0

    asyncio.run(scenario())
