"""Verify synthetic fixture outputs and local CLI composition independently of sockets."""

import asyncio

import httpx
import pytest
from starlette.types import ASGIApp

from app.integrations.mcp.synthetic_server import build_server, main


def test_synthetic_tools_are_typed_and_execute_without_a_model() -> None:
    """The fixture's echo/deadline/PID tools use only owned in-process state."""

    async def scenario() -> None:
        server = build_server()
        echo = await server.call_tool("echo", {"text": "typed"})
        assert isinstance(echo, tuple) and echo[1] == {"text": "typed"}
        delayed = await server.call_tool("slow_echo", {"text": "delayed", "delay": 0})
        assert isinstance(delayed, tuple) and delayed[1] == {"text": "delayed"}
        pid = await server.call_tool("server_pid", {})
        assert isinstance(pid, tuple) and int(pid[1]["pid"]) > 0

    asyncio.run(scenario())


def test_http_cli_composes_health_and_synthetic_auth(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The fake runner captures an actual ASGI app; auth never reflects credentials."""
    apps: list[ASGIApp] = []

    def run(app: ASGIApp, **options: object) -> None:
        apps.append(app)
        assert options["host"] == "127.0.0.1"

    monkeypatch.setattr("app.integrations.mcp.synthetic_server.uvicorn.run", run)
    monkeypatch.setenv("FIXTURE_TOKEN", "synthetic-token")
    monkeypatch.setattr(
        "sys.argv", ["server", "--transport", "http", "--token-env", "FIXTURE_TOKEN"]
    )
    main()

    async def scenario() -> None:
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=apps[0]), base_url="http://fixture"
        ) as client:
            health = await client.get("/health")
            assert health.json() == {"status": "ok", "synthetic": True}
            denied = await client.post(
                "/mcp",
                headers={"Authorization": "Bearer private-rejected-token"},
                json={},
            )
            assert denied.status_code == 401
            assert "private-rejected-token" not in denied.text

    asyncio.run(scenario())


def test_stdio_cli_uses_only_the_sdk_stdio_runner(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Selecting stdio never invokes a shell or starts an unrelated web service."""
    calls: list[str] = []

    def run(
        self: object, transport: str = "stdio", mount_path: str | None = None
    ) -> None:
        calls.append(transport)

    monkeypatch.setattr("mcp.server.fastmcp.FastMCP.run", run)
    monkeypatch.setattr("sys.argv", ["server"])
    main()
    assert calls == ["stdio"]


def test_http_cli_rejects_a_missing_named_fixture_token(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A configured auth fixture cannot silently start without its token."""
    monkeypatch.delenv("ABSENT_FIXTURE_TOKEN", raising=False)
    monkeypatch.setattr(
        "sys.argv",
        ["server", "--transport", "http", "--token-env", "ABSENT_FIXTURE_TOKEN"],
    )
    with pytest.raises(SystemExit) as failure:
        main()
    assert failure.value.code == 2
