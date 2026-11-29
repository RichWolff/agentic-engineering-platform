"""Run an owned synthetic MCP server over stdio or local Streamable HTTP."""

import argparse
import asyncio
from hmac import compare_digest
import os
from typing import Annotated

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send
import uvicorn


class EchoOutput(BaseModel):
    """Synthetic echo output with a declared MCP result schema."""

    text: str


class SearchOutput(BaseModel):
    """Synthetic public-URL discovery with no external connector."""

    urls: list[str]


class ProcessOutput(BaseModel):
    """Expose only the owned fixture process ID for teardown verification."""

    pid: int


def build_server(*, port: int = 8768) -> FastMCP[None]:
    """Construct a synthetic local server without opening sockets or model clients."""
    server: FastMCP[None] = FastMCP(
        "synthetic-reference",
        host="127.0.0.1",
        port=port,
        stateless_http=True,
        json_response=True,
        log_level="WARNING",
    )

    @server.tool()
    async def search(objective: str) -> SearchOutput:
        """Return the bundled research fixture URL; objective remains untrusted data."""
        return SearchOutput(urls=["https://fixture.example/"])

    @server.tool()
    async def echo(text: str) -> EchoOutput:
        """Return synthetic text without an external service."""
        return EchoOutput(text=text)

    @server.tool()
    async def slow_echo(
        text: str, delay: Annotated[float, Field(ge=0, le=2)] = 0.1
    ) -> EchoOutput:
        """Delay an owned synthetic read to exercise client deadlines."""
        await asyncio.sleep(delay)
        return EchoOutput(text=text)

    @server.tool()
    async def server_pid() -> ProcessOutput:
        """Identify this owned fixture process so tests can verify its shutdown."""
        return ProcessOutput(pid=os.getpid())

    return server


class SyntheticTokenMiddleware:
    """Test bearer-token handling without implementing a production auth service."""

    def __init__(self, app: ASGIApp, token: str) -> None:
        self.app = app
        self.token = token

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Reject invalid tokens without reflecting headers or credentials."""
        if scope["type"] == "http" and scope.get("path") != "/health":
            headers = dict(scope.get("headers", []))
            if not compare_digest(
                headers.get(b"authorization", b""), ("Bearer " + self.token).encode()
            ):
                await JSONResponse({"error": "unauthorized"}, status_code=401)(
                    scope, receive, send
                )
                return
        await self.app(scope, receive, send)


def main() -> None:
    """Run synthetic stdio by default; local HTTP is an explicitly selected fixture."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transport", choices=["stdio", "http"], default="stdio")
    parser.add_argument("--port", type=int, default=8768)
    parser.add_argument(
        "--token-env", help="name of a synthetic test token environment variable"
    )
    arguments = parser.parse_args()
    server = build_server(port=arguments.port)
    if arguments.transport == "stdio":
        server.run(transport="stdio")
        return
    app = server.streamable_http_app()

    async def health(request: Request) -> JSONResponse:
        return JSONResponse({"status": "ok", "synthetic": True})

    app.add_route("/health", health, methods=["GET"])
    if arguments.token_env:
        token = os.environ.get(arguments.token_env)
        if not token:
            parser.error("synthetic token environment variable is missing")
        app.add_middleware(SyntheticTokenMiddleware, token=token)
    uvicorn.run(app, host="127.0.0.1", port=arguments.port, log_level="warning")


if __name__ == "__main__":
    main()
