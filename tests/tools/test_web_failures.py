"""Cover public error privacy, robots failure and resource exhaustion boundaries."""

import anyio
import pytest

from app.tools.web import (
    FixtureTransport,
    PublicWebFetcher,
    WebError,
    WebPolicy,
    WebResponse,
    discover_sitemap,
    extract_links,
    normalize_text,
    validate_url,
)
from app.tools.web_network import HTTPTransport, PinnedNetworkBackend, resolve_addresses


@pytest.fixture
def anyio_backend() -> str:
    """Use the service's async backend for cancellation/deadline checks."""
    return "asyncio"


class FailedTransport(FixtureTransport):
    """Simulate an untrusted adapter exception without opening a network session."""

    async def get(
        self, url: str, *, max_bytes: int, timeout_seconds: float
    ) -> WebResponse:
        """Return unsafe exception text for the boundary to classify safely."""
        raise RuntimeError("secret endpoint or credential must not escape")


class SlowTransport(FixtureTransport):
    """Simulate a stalled remote response while remaining cancellation-aware."""

    async def get(
        self, url: str, *, max_bytes: int, timeout_seconds: float
    ) -> WebResponse:
        """Exceed the caller's deadline without using an external service."""
        await anyio.sleep(1)
        return WebResponse(status=200, headers={}, body=b"")


@pytest.mark.anyio
@pytest.mark.parametrize("operation", ["fetch", "sitemap"])
async def test_adapter_exceptions_and_deadlines_are_safe(operation: str) -> None:
    """Neither raw remote failures nor indefinite waits become public output."""
    for transport, code in [
        (FailedTransport({}), "fetch_failed"),
        (SlowTransport({}), "timeout"),
    ]:
        async with PublicWebFetcher(
            WebPolicy(
                allowed_domains=("site.example",),
                timeout_seconds=0.01,
                min_interval_seconds=0,
            ),
            transport=transport,
        ) as fetcher:
            method = fetcher.fetch if operation == "fetch" else fetcher.sitemap
            with pytest.raises(WebError, match=code) as failure:
                await method("https://site.example/")
            assert "secret" not in str(failure.value)


@pytest.mark.anyio
@pytest.mark.parametrize("status", [403, 429, 500])
async def test_unavailable_robots_does_not_allow_page_retrieval(status: int) -> None:
    """Failure to establish robots policy fails closed rather than silently crawling."""
    transport = FixtureTransport(
        {
            "https://site.example/robots.txt": WebResponse(
                status=status, headers={}, body=b""
            )
        }
    )
    async with PublicWebFetcher(
        WebPolicy(allowed_domains=("site.example",), min_interval_seconds=0),
        transport=transport,
    ) as fetcher:
        with pytest.raises(WebError, match="robots_unavailable"):
            await fetcher.fetch("https://site.example/")
    assert transport.calls == ["https://site.example/robots.txt"]


@pytest.mark.anyio
@pytest.mark.parametrize(
    "response,code",
    [
        (WebResponse(status=302, headers={}, body=b""), "invalid_redirect"),
        (
            WebResponse(
                status=302, headers={"location": "http://site.example/"}, body=b""
            ),
            "unsafe_redirect",
        ),
        (
            WebResponse(
                status=200,
                headers={"content-type": "text/html; charset=not-an-encoding"},
                body=b"body",
            ),
            "unsupported_content",
        ),
    ],
)
async def test_bad_redirect_or_charset_fails_safely(
    response: WebResponse, code: str
) -> None:
    """Malformed metadata never weakens scheme or extraction rules."""
    async with PublicWebFetcher(
        WebPolicy(allowed_domains=("site.example",), min_interval_seconds=0),
        transport=FixtureTransport({"https://site.example/": response}),
    ) as fetcher:
        with pytest.raises(WebError, match=code):
            await fetcher.fetch("https://site.example/")


@pytest.mark.anyio
async def test_exhausted_total_budget_prevents_new_request() -> None:
    """An exact accepted-byte boundary stops subsequent requests before transport IO."""
    transport = FixtureTransport({"https://site.example/": "ok"})
    async with PublicWebFetcher(
        WebPolicy(
            allowed_domains=("site.example",), max_total_bytes=2, min_interval_seconds=0
        ),
        transport=transport,
    ) as fetcher:
        await fetcher.fetch("https://site.example/")
        count = len(transport.calls)
        with pytest.raises(WebError, match="body_limit"):
            await fetcher.fetch("https://site.example/")
        assert len(transport.calls) == count


@pytest.mark.anyio
@pytest.mark.parametrize(
    "response,code",
    [
        (WebResponse(status=404, headers={}, body=b""), "http_error"),
        (
            WebResponse(
                status=200, headers={"content-type": "text/html"}, body=b"<p>HTML</p>"
            ),
            "unsupported_content",
        ),
    ],
)
async def test_sitemap_requires_a_successful_xml_response(
    response: WebResponse, code: str
) -> None:
    """Ordinary HTML and failed responses cannot masquerade as sitemap XML."""
    async with PublicWebFetcher(
        WebPolicy(allowed_domains=("site.example",), min_interval_seconds=0),
        transport=FixtureTransport({"https://site.example/sitemap.xml": response}),
    ) as fetcher:
        with pytest.raises(WebError, match=code):
            await fetcher.sitemap("https://site.example/sitemap.xml")


@pytest.mark.anyio
async def test_default_transport_has_no_private_url_or_unix_socket_bypass() -> None:
    """Default composition rejects unsafe targets before any DNS or socket work."""
    fetcher = PublicWebFetcher(WebPolicy(allowed_domains=("site.example",)))
    assert isinstance(fetcher.transport, HTTPTransport)
    with pytest.raises(WebError):
        await fetcher.fetch("http://127.0.0.1/")
    await fetcher.aclose()
    with pytest.raises(WebError, match="closed"):
        async with fetcher:
            pass
    backend = PinnedNetworkBackend()
    with pytest.raises(WebError, match="unsafe_transport"):
        await backend.connect_unix_socket("/tmp/not-a-real-socket")
    with pytest.raises(WebError, match="unsafe_port"):
        await backend.connect_tcp("site.example", 22)


@pytest.mark.anyio
async def test_default_resolver_requests_all_tcp_answers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """System resolution returns numeric IPv4/IPv6 answers without preselecting one."""
    import socket

    async def answers(
        host: str, port: int, **kwargs: object
    ) -> list[tuple[int, int, int, str, tuple[str, int]]]:
        assert host == "site.example" and port == 443
        assert kwargs["type"] == socket.SOCK_STREAM
        return [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.8.8", 443)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("1.1.1.1", 443)),
        ]

    monkeypatch.setattr(anyio, "getaddrinfo", answers)
    assert await resolve_addresses("site.example", 443) == ["1.1.1.1", "8.8.8.8"]


def test_extraction_ignores_nested_hidden_content_and_bad_or_duplicate_links() -> None:
    """Hidden text, off-scope links and duplicate fragments do not pollute evidence."""
    html = '<template><p>hidden</p></template><style>secret</style><p>visible</p><a href="https://evil.example/">Evil</a><a href="/next#one">A</a><a href="/next#two">B</a>'
    assert normalize_text(html) == "visible Evil A B"
    assert extract_links(html, "https://site.example/", ("site.example",)) == [
        "https://site.example/next"
    ]
    assert discover_sitemap(
        "<urlset><url><loc></loc></url><url><loc>https://site.example/a</loc></url><url><loc>https://site.example/a</loc></url><url><loc>https://site.example/b</loc></url></urlset>",
        "https://site.example/sitemap.xml",
        ("site.example",),
        max_links=1,
    ) == ["https://site.example/a"]
    with pytest.raises(WebError, match="invalid_sitemap"):
        discover_sitemap(
            "<unclosed>", "https://site.example/sitemap.xml", ("site.example",)
        )


@pytest.mark.parametrize(
    "url",
    [
        "https://site.example:invalid/",
        "https://site.example/?api_key=private",
        "https://%31%32%37.0.0.1/",
        "https://-invalid.example/",
        "https://site.example/public%252fprivate",
    ],
)
def test_ambiguous_authority_credentials_and_paths_are_rejected(url: str) -> None:
    """Canonicalization cannot preserve alternate authority or credential spellings."""
    with pytest.raises(WebError):
        validate_url(url, ("site.example",))
