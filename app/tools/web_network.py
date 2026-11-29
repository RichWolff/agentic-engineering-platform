"""Resolve public destinations at connect time and stream bounded HTTP bodies."""

from collections.abc import Iterable
from dataclasses import dataclass
import ipaddress
import posixpath
import re
import socket
from typing import Protocol
from urllib.parse import parse_qsl, quote, urlsplit, urlunsplit

import anyio
import httpcore

SocketOption = (
    tuple[int, int, int]
    | tuple[int, int, bytes | bytearray]
    | tuple[int, int, None, int]
)


class WebError(ValueError):
    """Expose a safe category without remote response bodies or exception text."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class WebResponse:
    """Carry bounded raw bytes between an injected transport and extraction."""

    status: int
    headers: dict[str, str]
    body: bytes


class WebTransport(Protocol):
    """A trusted composition port; request payloads cannot select a transport."""

    async def get(
        self, url: str, *, max_bytes: int, timeout_seconds: float
    ) -> WebResponse:
        """Read at most the supplied limit or fail with a safe WebError."""
        ...

    async def aclose(self) -> None:
        """Release adapter resources at the end of a bounded crawl."""
        ...


class Resolver(Protocol):
    """Return numeric addresses for the hostname being connected to."""

    async def __call__(self, host: str, port: int) -> list[str]:
        """Resolve one TCP destination without opening its connection."""
        ...


def canonical_host(host: str) -> str:
    """Normalize a hostname or literal address without resolving it."""
    if not host or "%" in host or any(ord(char) < 33 for char in host):
        raise WebError("unsafe_url")
    try:
        return str(ipaddress.ip_address(host))
    except ValueError:
        pass
    try:
        normalized = host.rstrip(".").encode("idna").decode("ascii").lower()
    except UnicodeError:
        raise WebError("unsafe_url") from None
    if len(normalized) > 253 or not all(
        re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
        for label in normalized.split(".")
    ):
        raise WebError("unsafe_url")
    return normalized


def public_address(address: str) -> str:
    """Reject private, special, multicast, mapped and transition destinations."""
    if "%" in address:
        raise WebError("unsafe_address")
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        raise WebError("unsafe_address") from None
    if not ip.is_global or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
        raise WebError("unsafe_address")
    if isinstance(ip, ipaddress.IPv6Address):
        if (
            ip.ipv4_mapped is not None
            or ip.sixtofour is not None
            or ip.teredo is not None
            or ip in ipaddress.ip_network("64:ff9b::/96")
            or ip in ipaddress.ip_network("64:ff9b:1::/48")
        ):
            raise WebError("unsafe_address")
    return str(ip)


def validate_url(url: str, allowed_domains: tuple[str, ...]) -> str:
    """Return a canonical scoped HTTP(S) URL; no DNS preflight is substituted for pinning."""
    if (
        not url
        or len(url) > 4096
        or "\\" in url
        or any(ord(char) < 32 or ord(char) == 127 for char in url)
    ):
        raise WebError("unsafe_url")
    try:
        parsed = urlsplit(url)
        if (
            parsed.scheme.lower() not in {"http", "https"}
            or parsed.username is not None
            or parsed.password is not None
            or parsed.hostname is None
        ):
            raise WebError("unsafe_url")
        host = canonical_host(parsed.hostname)
        port = parsed.port
    except ValueError, UnicodeError:
        raise WebError("unsafe_url") from None
    if host == "localhost" or host.endswith(".localhost"):
        raise WebError("unsafe_address")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        public_address(host)
    if host not in {canonical_host(domain) for domain in allowed_domains}:
        raise WebError("blocked_domain")
    scheme = parsed.scheme.lower()
    if port is not None and port != (443 if scheme == "https" else 80):
        raise WebError("unsafe_port")
    if any(
        key.lower().replace("-", "_")
        in {"api_key", "access_token", "authorization", "password"}
        for key, _ in parse_qsl(parsed.query)
    ):
        raise WebError("unsafe_url")
    authority = f"[{host}]" if ":" in host else host
    raw_path = parsed.path or "/"
    if re.search(r"%(?:2f|5c|25)", raw_path, re.IGNORECASE):
        raise WebError("unsafe_url")
    dot_path = re.sub(r"%2e", ".", raw_path, flags=re.IGNORECASE)
    normalized_path = posixpath.normpath("/" + dot_path.lstrip("/"))
    normalized_path = re.sub(r"/+", "/", normalized_path)
    if raw_path.endswith("/") and normalized_path != "/":
        normalized_path += "/"
    path = quote(normalized_path, safe="/:@!$&'()*+,;=-._~%")
    query = quote(parsed.query, safe="=&/:?@!$'()*+,;~-._%")
    return urlunsplit((scheme, authority, path, query, ""))


async def resolve_addresses(host: str, port: int) -> list[str]:
    """Resolve all TCP answers; the caller approves every answer before dialing."""
    answers = await anyio.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    return sorted({answer[4][0] for answer in answers})


class PinnedNetworkBackend(httpcore.AsyncNetworkBackend):
    """Pin each TCP connection to an approved numeric IP while preserving TLS SNI.

    HTTPcore owns HTTP and TLS and passes the original origin hostname to
    start_tls. The delegate only sees a numeric public IP, eliminating a second
    hostname lookup/rebinding window. Injected resolvers/backends are trusted test
    composition, never URL parameters or public request flags.
    """

    def __init__(
        self,
        *,
        resolver: Resolver = resolve_addresses,
        backend: httpcore.AsyncNetworkBackend | None = None,
    ) -> None:
        self.resolver = resolver
        self.backend = backend or httpcore.AnyIOBackend()

    async def connect_tcp(
        self,
        host: str,
        port: int,
        timeout: float | None = None,
        local_address: str | None = None,
        socket_options: Iterable[SocketOption] | None = None,
    ) -> httpcore.AsyncNetworkStream:
        """Resolve and validate every address inside the connection deadline."""
        if port not in {80, 443}:
            raise WebError("unsafe_port")
        with anyio.fail_after(timeout if timeout is not None else 10):
            addresses = await self.resolver(host, port)
            if not addresses:
                raise WebError("unsafe_address")
            approved = [public_address(address) for address in addresses]
            return await self.backend.connect_tcp(
                approved[0],
                port,
                timeout=timeout,
                local_address=local_address,
                socket_options=socket_options,
            )

    async def connect_unix_socket(
        self,
        path: str,
        timeout: float | None = None,
        socket_options: Iterable[SocketOption] | None = None,
    ) -> httpcore.AsyncNetworkStream:
        """Public website tools never connect to local Unix sockets."""
        raise WebError("unsafe_transport")

    async def sleep(self, seconds: float) -> None:
        """Support HTTPcore's backend contract without enabling request retries."""
        await anyio.sleep(seconds)


class HTTPTransport:
    """Perform GET-only, non-proxied HTTP with bounded raw streaming and no redirects."""

    def __init__(self, *, backend: httpcore.AsyncNetworkBackend | None = None) -> None:
        self.backend = backend or PinnedNetworkBackend()
        self.closed = False

    async def get(
        self, url: str, *, max_bytes: int, timeout_seconds: float
    ) -> WebResponse:
        """Close the connection on success, cancellation, size failure, or error."""
        if self.closed:
            raise WebError("closed")
        try:
            with anyio.fail_after(timeout_seconds):
                async with httpcore.AsyncConnectionPool(
                    network_backend=self.backend,
                    max_connections=1,
                    max_keepalive_connections=0,
                    retries=0,
                ) as pool:
                    async with pool.stream(
                        "GET",
                        url,
                        headers={
                            "User-Agent": "AgenticTemplateResearch/1.0",
                            "Accept": "text/html,text/plain,application/xml,text/xml",
                            "Accept-Encoding": "identity",
                        },
                        extensions={
                            "timeout": {
                                "connect": timeout_seconds,
                                "read": timeout_seconds,
                                "write": timeout_seconds,
                                "pool": timeout_seconds,
                            }
                        },
                    ) as response:
                        headers = {
                            key.decode("ascii").lower(): value.decode("latin-1")
                            for key, value in response.headers
                        }
                        if (
                            headers.get("content-encoding", "identity").lower()
                            != "identity"
                        ):
                            raise WebError("unsupported_content")
                        length = headers.get("content-length")
                        if length is not None and (
                            not length.isdecimal() or int(length) > max_bytes
                        ):
                            raise WebError("body_limit")
                        body = bytearray()
                        async for chunk in response.aiter_stream():
                            if len(body) + len(chunk) > max_bytes:
                                raise WebError("body_limit")
                            body.extend(chunk)
                        return WebResponse(
                            status=response.status, headers=headers, body=bytes(body)
                        )
        except TimeoutError, httpcore.TimeoutException:
            raise WebError("timeout") from None
        except (
            httpcore.NetworkError,
            httpcore.ProtocolError,
            httpcore.ProxyError,
            OSError,
        ):
            raise WebError("transport_error") from None

    async def aclose(self) -> None:
        """Disable further requests; every GET already closes its pool in context."""
        self.closed = True
