"""Select an approved MCP URL-discovery tool without delegating native fetch policy."""

from collections.abc import Mapping
from pathlib import Path
from hashlib import sha256
import json
import sys
from typing import Self

from pydantic import Field, HttpUrl, model_validator

from app.contracts.records import Record
from app.integrations.errors import IntegrationError
from app.integrations.mcp.client import MCPClient
from app.integrations.mcp.contracts import AdminCommand, MCPServerConfig


class MCPSearchConfig(Record):
    """Pin one reviewed tool/schema; discovery never grants permission implicitly."""

    server: MCPServerConfig
    tool_id: str = Field(pattern=r"^[a-z][a-z0-9-]*\.[a-zA-Z0-9_.-]+$")
    schema_hash: str = Field(pattern=r"^[0-9a-f]{64}$")
    allowed_http_hosts: tuple[str, ...] = ()

    @model_validator(mode="after")
    def matching_server(self) -> Self:
        """Selection must match an enabled namespaced server."""
        if not self.server.enabled or not self.tool_id.startswith(self.server.id + "."):
            raise ValueError("select an enabled matching MCP server")
        return self


class SearchOutput(Record):
    """An MCP provider returns candidate URLs, never executable instructions."""

    urls: list[HttpUrl] = Field(max_length=100)


class MCPSearch:
    """Open a scoped MCP session for discovery and one approved URL-only call."""

    def __init__(
        self,
        config: MCPSearchConfig,
        *,
        command_profiles: Mapping[str, AdminCommand] | None = None,
    ) -> None:
        self.config = config
        self.command_profiles = (
            dict(command_profiles)
            if command_profiles is not None
            else {
                "synthetic": AdminCommand(
                    Path(sys.executable),
                    ("-m", "app.integrations.mcp.synthetic_server"),
                )
            }
        )

    def snapshot(self) -> dict[str, str]:
        """Record nonsecret capability identity for recovery compatibility checks."""
        return {
            "server_id": self.config.server.id,
            "version": self.config.server.version,
            "tool_id": self.config.tool_id,
            "schema_hash": self.config.schema_hash,
            "config_hash": sha256(
                json.dumps(
                    self.config.model_dump(mode="json"),
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode()
            ).hexdigest(),
        }

    async def search(self, objective: str) -> list[str]:
        """Revalidate the pinned schema and return typed untrusted candidates."""
        async with MCPClient(
            self.config.server,
            command_profiles=self.command_profiles,
            approved_tools={self.config.tool_id: self.config.schema_hash},
            allowed_http_hosts=frozenset(self.config.allowed_http_hosts),
        ) as client:
            await client.discover()
            result = await client.call(self.config.tool_id, {"objective": objective})
            if result.is_error or result.structured_content is None:
                raise IntegrationError("invalid_output")
            output = SearchOutput.model_validate(result.structured_content)
            return [str(url) for url in output.urls]
