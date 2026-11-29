"""Exercise real owned MCP stdio/HTTP sessions without external services."""

import asyncio
from collections.abc import Iterator
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time

import httpx
import pytest
from pydantic import HttpUrl, SecretStr

from app.integrations.mcp.client import MCPClient
from app.integrations.mcp.contracts import (
    AdminCommand,
    IntegrationError,
    MCPServerConfig,
)
from app.integrations.mcp.synthetic_server import build_server

pytestmark = pytest.mark.integration
ROOT = Path(__file__).resolve().parents[2]


def test_stdio_initializes_calls_and_shuts_down_owned_process() -> None:
    """The official stdio transport discovers/invokes and reaps its child."""

    async def scenario() -> None:
        config = MCPServerConfig(
            id="stdio", transport="stdio", stdio_profile="synthetic", enabled=True
        )
        commands = {
            "synthetic": AdminCommand(
                Path(sys.executable), ("-m", "app.integrations.mcp.synthetic_server")
            )
        }
        async with MCPClient(config, command_profiles=commands) as discovery:
            tools = await discovery.discover()
            approvals = {tool.id: tool.schema_hash for tool in tools}
            assert discovery.protocol_version
        async with MCPClient(
            config, command_profiles=commands, approved_tools=approvals
        ) as connection:
            echo = await connection.call("stdio.echo", {"text": "real stdio"})
            assert echo.structured_content == {"text": "real stdio"}
            pid_result = await connection.call("stdio.server_pid", {})
            assert pid_result.structured_content is not None
            pid = int(str(pid_result.structured_content["pid"]))
            os.kill(pid, 0)
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.02)
        else:
            pytest.fail("owned MCP subprocess remained alive after session close")
        with pytest.raises(IntegrationError) as failure:
            await connection.discover()
        assert failure.value.code == "not_connected"

    asyncio.run(scenario())


@pytest.fixture
def http_server() -> Iterator[str]:
    """Start one local synthetic ASGI server and always terminate only that process."""
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    with tempfile.TemporaryFile(mode="w+t") as diagnostics:
        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "app.integrations.mcp.synthetic_server",
                "--transport",
                "http",
                "--port",
                str(port),
                "--token-env",
                "SYNTHETIC_MCP_TOKEN",
            ],
            cwd=ROOT,
            env={"PATH": os.defpath, "SYNTHETIC_MCP_TOKEN": "synthetic-test-token"},
            stdout=diagnostics,
            stderr=diagnostics,
        )
        try:
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    pytest.fail("synthetic MCP HTTP server exited during startup")
                try:
                    if (
                        httpx.get(
                            f"http://127.0.0.1:{port}/health",
                            timeout=0.2,
                            trust_env=False,
                        ).status_code
                        == 200
                    ):
                        break
                except httpx.HTTPError:
                    time.sleep(0.03)
            else:
                pytest.fail("synthetic MCP HTTP server was not ready")
            yield f"http://127.0.0.1:{port}/mcp"
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


def http_client(
    url: str,
    *,
    approved: dict[str, str] | None = None,
    token: str = "synthetic-test-token",
    timeout: float = 2,
) -> MCPClient:
    """Grant loopback only from trusted test composition, never server config."""
    return MCPClient(
        MCPServerConfig(
            id="http",
            transport="http",
            url=HttpUrl(url),
            token_env="SYNTHETIC_MCP_TOKEN",
            enabled=True,
            timeout_seconds=timeout,
        ),
        allow_loopback_http=True,
        credential_resolver=lambda name: SecretStr(token),
        approved_tools=approved or {},
    )


def test_http_discovers_and_calls_with_explicit_authentication(
    http_server: str,
) -> None:
    """Real Streamable HTTP performs initialize/discover/call/teardown."""

    async def scenario() -> None:
        async with http_client(http_server) as discovery:
            descriptors = await discovery.discover()
            approved = {tool.id: tool.schema_hash for tool in descriptors}
            assert discovery.server_capabilities is not None
        async with http_client(http_server, approved=approved) as connection:
            result = await connection.call("http.echo", {"text": "real HTTP"})
            assert result.structured_content == {"text": "real HTTP"}

    asyncio.run(scenario())


def test_http_auth_failure_is_sanitized(http_server: str) -> None:
    """A refused token cannot leak through a raw transport error."""

    async def scenario() -> None:
        with pytest.raises(IntegrationError) as failure:
            async with http_client(http_server, token="sensitive-rejected-token"):
                pass
        assert failure.value.code == "connection_failed"
        assert "sensitive-rejected-token" not in str(failure.value)

    asyncio.run(scenario())


def test_http_call_timeout_is_bounded_and_session_closes(http_server: str) -> None:
    """An approved slow read cannot overrun the configured call budget."""

    async def scenario() -> None:
        async with http_client(http_server) as discovery:
            tools = await discovery.discover()
            approved = {tool.id: tool.schema_hash for tool in tools}
        async with http_client(
            http_server, approved=approved, timeout=0.15
        ) as connection:
            with pytest.raises(IntegrationError) as failure:
                await connection.call("http.slow_echo", {"text": "bounded", "delay": 1})
            assert failure.value.code == "timeout"

    asyncio.run(scenario())


def test_synthetic_server_builds_without_an_external_platform() -> None:
    """Construction selects only owned synthetic tools, not live business SDKs."""
    server = build_server()
    assert server.name == "synthetic-reference"
