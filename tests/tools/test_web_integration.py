"""Retrieve a real local fixture through trusted test-only socket composition."""

from collections.abc import AsyncIterator, Iterable
from contextlib import asynccontextmanager
from dataclasses import dataclass

import anyio
from anyio.abc import SocketAttribute, SocketStream
import httpcore
import pytest

from app.tools.web import PublicWebFetcher, WebPolicy
from app.tools.web_network import HTTPTransport, PinnedNetworkBackend, SocketOption

pytestmark = pytest.mark.integration


@pytest.fixture
def anyio_backend() -> str:
    """Run local protocol integration using the ASGI service's async backend."""
    return "asyncio"


@dataclass
class FixtureSite:
    """Expose only resources owned by one disposable test listener."""

    port: int
    requests: list[str]
    slow_peer_closed: anyio.Event


@asynccontextmanager
async def fixture_site() -> AsyncIterator[FixtureSite]:
    """Serve public-shaped synthetic pages on an ephemeral loopback listener."""
    listener = await anyio.create_tcp_listener(local_host="127.0.0.1", local_port=0)
    address = listener.extra(SocketAttribute.local_address)
    site = FixtureSite(
        port=int(address[1]), requests=[], slow_peer_closed=anyio.Event()
    )

    async def handle(stream: SocketStream) -> None:
        async with stream:
            request = bytearray()
            while b"\r\n\r\n" not in request:
                request.extend(await stream.receive(8192))
                if len(request) > 8192:
                    return
            path = bytes(request).split(b"\r\n", 1)[0].split(b" ")[1].decode("ascii")
            site.requests.append(path)
            if path == "/slow":
                await stream.send(
                    b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 1000\r\n\r\n"
                )
                try:
                    await stream.receive()
                except anyio.EndOfStream:
                    site.slow_peer_closed.set()
                return
            status = "404 Not Found" if path == "/robots.txt" else "200 OK"
            body = (
                b""
                if path == "/robots.txt"
                else b'<title>Fixture</title><p>Verified local fact.</p><a href="/next">Next</a>'
            )
            header = f"HTTP/1.1 {status}\r\nContent-Type: text/html\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode(
                "ascii"
            )
            await stream.send(header + body)

    async with listener, anyio.create_task_group() as group:
        group.start_soon(listener.serve, handle)
        try:
            yield site
        finally:
            group.cancel_scope.cancel()


class LocalFixtureBackend(httpcore.AsyncNetworkBackend):
    """Rewrite an approved synthetic address to the owned listener only in tests.

    Production has no equivalent private-network flag or configuration option.
    The outer PinnedNetworkBackend's numeric-IP delegation is asserted separately.
    """

    def __init__(self, port: int) -> None:
        self.port = port
        self.delegate = httpcore.AnyIOBackend()
        self.calls: list[str] = []

    async def connect_tcp(
        self,
        host: str,
        port: int,
        timeout: float | None = None,
        local_address: str | None = None,
        socket_options: Iterable[SocketOption] | None = None,
    ) -> httpcore.AsyncNetworkStream:
        """Connect only to the test-owned port while asserting the approved address."""
        assert host == "8.8.8.8"
        self.calls.append(host)
        return await self.delegate.connect_tcp("127.0.0.1", self.port, timeout=timeout)


async def fixture_resolver(host: str, port: int) -> list[str]:
    """Associate a public-shaped fixture identity with a synthetic approved answer."""
    assert host == "fixture.example" and port == 80
    return ["8.8.8.8"]


@pytest.mark.anyio
async def test_real_fixture_http_retrieval_uses_injected_trusted_composition() -> None:
    """Parse an actual HTTP exchange without permitting private URLs in production."""
    async with fixture_site() as site:
        backend = LocalFixtureBackend(site.port)
        transport = HTTPTransport(
            backend=PinnedNetworkBackend(resolver=fixture_resolver, backend=backend)
        )
        async with PublicWebFetcher(
            WebPolicy(allowed_domains=("fixture.example",), min_interval_seconds=0),
            transport=transport,
        ) as fetcher:
            page = await fetcher.fetch("http://fixture.example/")
            assert page.url == "http://fixture.example/"
            assert page.title == "Fixture"
            assert "Verified local fact." in page.text
            assert page.links == ["http://fixture.example/next"]
            assert site.requests == ["/robots.txt", "/"]
            assert backend.calls == ["8.8.8.8", "8.8.8.8"]
        assert transport.closed


@pytest.mark.anyio
async def test_cancellation_closes_an_actual_incomplete_response_stream() -> None:
    """Cancelling a crawl releases its real socket rather than leaking a pending body."""
    async with fixture_site() as site:
        transport = HTTPTransport(
            backend=PinnedNetworkBackend(
                resolver=fixture_resolver, backend=LocalFixtureBackend(site.port)
            )
        )
        async with PublicWebFetcher(
            WebPolicy(allowed_domains=("fixture.example",), min_interval_seconds=0),
            transport=transport,
        ) as fetcher:
            with anyio.move_on_after(0.1) as cancel_scope:
                await fetcher.fetch("http://fixture.example/slow")
            assert cancel_scope.cancel_called
            with anyio.fail_after(1):
                await site.slow_peer_closed.wait()
        assert transport.closed
