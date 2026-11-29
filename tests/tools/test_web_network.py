"""Verify connection-time DNS pinning, TLS identity, and bounded wire behavior."""

from collections.abc import Iterable
import ssl

import anyio
import httpcore
import pytest

from app.tools.web import PublicWebFetcher, WebError, WebPolicy
from app.tools.web_network import (
    HTTPTransport,
    PinnedNetworkBackend,
    SocketOption,
    public_address,
)


@pytest.fixture
def anyio_backend() -> str:
    """Run the async transport under the service's supported backend."""
    return "asyncio"


class RecordingStream(httpcore.AsyncMockStream):
    """Capture TLS identity and request headers while replaying synthetic bytes."""

    def __init__(self, response: bytes) -> None:
        super().__init__([response])
        self.tls_hostname: str | None = None
        self.verified_context = False
        self.written = bytearray()
        self.was_closed = False

    async def start_tls(
        self,
        ssl_context: ssl.SSLContext,
        server_hostname: str | None = None,
        timeout: float | None = None,
    ) -> httpcore.AsyncNetworkStream:
        """Keep original host identity visible in the test, without real inference."""
        self.tls_hostname = server_hostname
        self.verified_context = (
            ssl_context.check_hostname and ssl_context.verify_mode == ssl.CERT_REQUIRED
        )
        return self

    async def write(self, buffer: bytes, timeout: float | None = None) -> None:
        """Capture bytes that would be sent to the approved destination."""
        self.written.extend(buffer)

    async def aclose(self) -> None:
        """Record deterministic stream cleanup."""
        self.was_closed = True
        await super().aclose()


class RecordingBackend(httpcore.AsyncNetworkBackend):
    """A trusted socket substitute records which numeric address gets dialed."""

    def __init__(self, responses: list[bytes] | None = None) -> None:
        self.responses = responses or [
            b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nContent-Type: text/plain\r\n\r\nok"
        ]
        self.calls: list[tuple[str, int]] = []
        self.streams: list[RecordingStream] = []

    async def connect_tcp(
        self,
        host: str,
        port: int,
        timeout: float | None = None,
        local_address: str | None = None,
        socket_options: Iterable[SocketOption] | None = None,
    ) -> httpcore.AsyncNetworkStream:
        """Do not resolve the hostname a second time after approval."""
        self.calls.append((host, port))
        stream = RecordingStream(self.responses.pop(0))
        self.streams.append(stream)
        return stream


@pytest.mark.anyio
async def test_dns_is_checked_at_connect_time_and_only_numeric_ip_is_dialed() -> None:
    """Rebinding after the approved answer cannot change the delegated hostname."""
    lookups: list[str] = []

    async def resolver(host: str, port: int) -> list[str]:
        lookups.append(host)
        return ["8.8.8.8"] if len(lookups) == 1 else ["127.0.0.1"]

    wire = RecordingBackend()
    backend = PinnedNetworkBackend(resolver=resolver, backend=wire)
    await backend.connect_tcp("site.example", 443)
    assert wire.calls == [("8.8.8.8", 443)]
    with pytest.raises(WebError, match="unsafe_address"):
        await backend.connect_tcp("site.example", 443)
    assert wire.calls == [("8.8.8.8", 443)]
    assert lookups == ["site.example", "site.example"]


@pytest.mark.anyio
@pytest.mark.parametrize(
    "addresses",
    [
        [],
        ["8.8.8.8", "10.0.0.1"],
        ["169.254.169.254"],
        ["100.64.0.1"],
        ["::ffff:8.8.8.8"],
        ["64:ff9b::808:808"],
        ["2002:808:808::"],
        ["::1"],
        ["invalid"],
        ["2001:4860:4860::8888%lo"],
    ],
)
async def test_any_unsafe_dns_answer_blocks_connection(addresses: list[str]) -> None:
    """Mixed DNS answers must not fall back to an internal or translated address."""

    async def resolver(host: str, port: int) -> list[str]:
        return addresses

    wire = RecordingBackend()
    with pytest.raises(WebError, match="unsafe_address"):
        await PinnedNetworkBackend(resolver=resolver, backend=wire).connect_tcp(
            "site.example", 443
        )
    assert wire.calls == []


@pytest.mark.anyio
async def test_httpcore_preserves_original_sni_host_header_and_closes_stream(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Pinning changes only socket addressing, not certificate/hostname checks."""

    async def resolver(host: str, port: int) -> list[str]:
        return ["8.8.8.8"]

    monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:1")
    wire = RecordingBackend()
    transport = HTTPTransport(
        backend=PinnedNetworkBackend(resolver=resolver, backend=wire)
    )
    response = await transport.get(
        "https://site.example/", max_bytes=100, timeout_seconds=1
    )
    assert response.body == b"ok"
    assert wire.calls == [("8.8.8.8", 443)]
    stream = wire.streams[0]
    assert stream.tls_hostname == "site.example"
    assert stream.verified_context
    assert b"Host: site.example" in stream.written
    assert b"Accept-Encoding: identity" in stream.written
    assert stream.was_closed
    await transport.aclose()
    with pytest.raises(WebError, match="closed"):
        await transport.get("https://site.example/", max_bytes=100, timeout_seconds=1)


@pytest.mark.anyio
@pytest.mark.parametrize(
    "response",
    [
        b"HTTP/1.1 200 OK\r\nContent-Length: 100\r\n\r\nabc",
        b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\na\r\n0123456789\r\n0\r\n\r\n",
        b"HTTP/1.1 200 OK\r\nContent-Encoding: gzip\r\nContent-Length: 3\r\n\r\nzip",
    ],
)
async def test_oversize_or_compressed_wire_bodies_are_rejected_and_closed(
    response: bytes,
) -> None:
    """Header assertions and streamed bytes cannot bypass body/memory bounds."""
    wire = RecordingBackend([response])
    transport = HTTPTransport(backend=wire)
    with pytest.raises(WebError):
        await transport.get("https://site.example/", max_bytes=5, timeout_seconds=1)
    assert wire.streams[0].was_closed


@pytest.mark.anyio
async def test_redirect_dns_rebinding_cannot_reach_private_address() -> None:
    """Each new redirect connection performs fresh address approval."""
    calls = 0

    async def resolver(host: str, port: int) -> list[str]:
        nonlocal calls
        calls += 1
        return ["8.8.8.8"] if calls < 3 else ["127.0.0.1"]

    wire = RecordingBackend(
        [
            b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\n\r\n",
            b"HTTP/1.1 302 Found\r\nContent-Length: 0\r\nLocation: /next\r\n\r\n",
        ]
    )
    transport = HTTPTransport(
        backend=PinnedNetworkBackend(resolver=resolver, backend=wire)
    )
    fetcher = PublicWebFetcher(
        WebPolicy(allowed_domains=("site.example",), min_interval_seconds=0),
        transport=transport,
    )
    with pytest.raises(WebError, match="unsafe_address"):
        await fetcher.fetch("https://site.example/")
    assert wire.calls == [("8.8.8.8", 443), ("8.8.8.8", 443)]
    assert all(stream.was_closed for stream in wire.streams)
    await fetcher.aclose()


@pytest.mark.anyio
async def test_connection_resolution_timeout_is_bounded() -> None:
    """Slow resolution cannot evade the connection deadline."""

    async def resolver(host: str, port: int) -> list[str]:
        await anyio.sleep(1)
        return ["8.8.8.8"]

    wire = RecordingBackend()
    transport = HTTPTransport(
        backend=PinnedNetworkBackend(resolver=resolver, backend=wire)
    )
    with pytest.raises(WebError, match="timeout"):
        await transport.get(
            "https://site.example/", max_bytes=100, timeout_seconds=0.01
        )
    assert wire.calls == []


def test_global_ipv6_and_ipv4_are_accepted_but_special_ranges_are_not() -> None:
    """The public-address classifier supports normal IPv4 and native IPv6."""
    assert public_address("8.8.8.8") == "8.8.8.8"
    assert public_address("2001:4860:4860::8888") == "2001:4860:4860::8888"
    for address in ["0.0.0.0", "224.0.0.1", "240.0.0.1", "::", "ff02::1"]:
        with pytest.raises(WebError):
            public_address(address)
