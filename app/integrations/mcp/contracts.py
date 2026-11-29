"""Versioned MCP metadata and safe errors, independent of application workflows."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from contextlib import AsyncExitStack
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Protocol, Self

from mcp import types
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    JsonValue,
    SecretStr,
    model_validator,
)


from app.integrations.errors import IntegrationError as IntegrationError


class MCPRecord(BaseModel):
    """Reject unexpected configuration fields while preserving untrusted payload text."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


class MCPServerConfig(MCPRecord):
    """Choose an explicit server; credentials and executable arguments stay elsewhere."""

    id: str = Field(pattern=r"^[a-z][a-z0-9-]{0,63}$")
    version: str = "1.0.0"
    enabled: bool = False
    transport: Literal["stdio", "http"]
    stdio_profile: str | None = Field(default=None, pattern=r"^[a-z][a-z0-9-]{0,63}$")
    url: HttpUrl | None = None
    token_env: str | None = Field(default=None, pattern=r"^[A-Z][A-Z0-9_]{0,127}$")
    timeout_seconds: float = Field(default=10, gt=0, le=120)
    max_tools: int = Field(default=100, gt=0, le=1000)
    max_payload_bytes: int = Field(default=1024 * 1024, gt=0, le=16 * 1024 * 1024)

    @model_validator(mode="after")
    def matching_transport(self) -> Self:
        """Keep endpoint and executable-profile configuration unambiguous."""
        if self.transport == "stdio" and (
            self.stdio_profile is None
            or self.url is not None
            or self.token_env is not None
        ):
            raise ValueError("stdio requires a known profile and no HTTP configuration")
        if self.transport == "http" and (
            self.url is None or self.stdio_profile is not None
        ):
            raise ValueError("HTTP requires an endpoint and no executable profile")
        if self.url and (
            self.url.username
            or self.url.password
            or self.url.query
            or self.url.fragment
        ):
            raise ValueError("endpoint cannot embed credentials, query, or fragment")
        return self


@dataclass(frozen=True)
class AdminCommand:
    """An executable and fixed argv supplied by trusted composition, never requests."""

    executable: Path
    arguments: tuple[str, ...]


class DiscoveredTool(MCPRecord):
    """Untrusted remote metadata; discovery never changes approval state."""

    id: str
    server_id: str
    remote_name: str
    version: str = "1.0.0"
    description: str | None
    input_schema: dict[str, JsonValue]
    output_schema: dict[str, JsonValue] | None
    schema_hash: str
    side_effect: Literal["unknown"] = "unknown"
    permissions: tuple[str, ...] = ("mcp.call",)


class ToolEnvelope(MCPRecord):
    """Bounded protocol output; missing remote output schemas do not imply trust."""

    tool_id: str
    content: list[dict[str, JsonValue]]
    structured_content: dict[str, JsonValue] | None = None
    is_error: bool = False
    error_code: Literal["remote_error"] | None = None


class SessionPort(Protocol):
    """Small injectable bridge implemented by the official ClientSession."""

    async def initialize(self) -> types.InitializeResult:
        """Initialize and negotiate protocol capabilities."""
        ...

    async def list_tools(self, cursor: str | None, /) -> types.ListToolsResult:
        """Fetch one page of untrusted tool descriptions."""
        ...

    async def call_tool(
        self, name: str, arguments: dict[str, Any] | None = None
    ) -> types.CallToolResult:
        """Invoke one already-authorized capability without implicit mutation retries."""
        ...


SessionFactory = Callable[[AsyncExitStack], Awaitable[SessionPort]]
CredentialResolver = Callable[[str], SecretStr]
