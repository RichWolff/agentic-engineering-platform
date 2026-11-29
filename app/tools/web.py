"""Fetch scoped public websites with explicit budgets and untrusted-data outputs."""

from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from email.message import Message
import time
from types import TracebackType
from typing import Protocol, Self
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import anyio
from pydantic import AwareDatetime, Field, field_validator

from app.contracts.records import Record
from app.tools.web_network import (
    HTTPTransport,
    WebError,
    WebResponse,
    WebTransport,
    canonical_host,
    validate_url,
)
from app.tools.web_text import (
    chunk_text,
    discover_sitemap,
    extract_links,
    extract_title,
    hash_content,
    normalize_text,
)

__all__ = [
    "Fetcher",
    "FetchedPage",
    "WebPolicy",
    "WebError",
    "WebResponse",
    "FixtureTransport",
    "PublicWebFetcher",
    "chunk_text",
    "discover_sitemap",
    "extract_links",
    "hash_content",
    "normalize_text",
    "validate_url",
]


class WebPolicy(Record):
    """Set administrator-composed scope and bounded unauthenticated retrieval."""

    allowed_domains: tuple[str, ...] = Field(min_length=1)
    max_response_bytes: int = Field(default=1_000_000, gt=0, le=10_000_000)
    max_total_bytes: int = Field(default=5_000_000, gt=0, le=100_000_000)
    max_requests: int = Field(default=50, gt=0, le=1000)
    timeout_seconds: float = Field(default=10, gt=0, le=120)
    max_redirects: int = Field(default=3, ge=0, le=10)
    max_links: int = Field(default=100, gt=0, le=1000)
    min_interval_seconds: float = Field(default=0.1, ge=0, le=60)

    @field_validator("allowed_domains")
    @classmethod
    def normalize_domains(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        """Use exact normalized domains, never wildcard authority expansion."""
        return tuple(dict.fromkeys(canonical_host(value) for value in values))


class FetchedPage(Record):
    """Carry source provenance and normalized content; text never grants authority."""

    url: str
    title: str
    text: str
    content_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    retrieved_at: AwareDatetime
    links: list[str]
    content_type: str
    byte_count: int = Field(ge=0)


class Fetcher(Protocol):
    """Minimal retrieval port that research workflows can replace in tests."""

    async def fetch(self, url: str) -> FetchedPage:
        """Retrieve one bounded page and its evidence metadata."""
        ...


class FixtureTransport:
    """Provide trusted in-memory website fixtures without a public private-network flag."""

    def __init__(self, pages: Mapping[str, str | WebResponse]) -> None:
        self.pages = dict(pages)
        self.calls: list[str] = []
        self.closed = False

    async def get(
        self, url: str, *, max_bytes: int, timeout_seconds: float
    ) -> WebResponse:
        """Return the selected synthetic response; missing paths respond 404."""
        if self.closed:
            raise WebError("closed")
        self.calls.append(url)
        value = self.pages.get(url)
        response = (
            value
            if isinstance(value, WebResponse)
            else WebResponse(
                status=200 if value is not None else 404,
                headers={"content-type": "text/html; charset=utf-8"},
                body=value.encode("utf-8") if value is not None else b"",
            )
        )
        if len(response.body) > max_bytes:
            raise WebError("body_limit")
        return WebResponse(
            status=response.status,
            headers={key.lower(): value for key, value in response.headers.items()},
            body=response.body,
        )

    async def aclose(self) -> None:
        """Close a synthetic transport without acquiring external resources."""
        self.closed = True


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _decode(response: WebResponse) -> tuple[str, str]:
    message = Message()
    message["content-type"] = response.headers.get("content-type", "text/plain")
    charset = message.get_content_charset() or "utf-8"
    try:
        return (
            response.body.decode(charset, errors="replace"),
            message.get_content_type(),
        )
    except LookupError:
        raise WebError("unsupported_content") from None


class PublicWebFetcher:
    """Apply robots, scope, redirects, rate, request, byte and time budgets.

    Default networking approves DNS answers at connection time and preserves
    TLS hostname verification. A supplied transport is trusted composition for
    fixtures; URL data cannot select that dependency or expand its policy.
    One instance represents a bounded crawl, not a process-global cache.
    """

    def __init__(
        self,
        policy: WebPolicy,
        *,
        transport: WebTransport | None = None,
        clock: Callable[[], datetime] = _utc_now,
    ) -> None:
        self.policy = policy
        self.transport = transport or HTTPTransport()
        self.clock = clock
        self.request_count = 0
        self.bytes_read = 0
        self._robots: dict[str, RobotFileParser | None] = {}
        self._next_request: dict[str, float] = {}
        self._crawl_delay: dict[str, float] = {}
        self._request_lock = anyio.Lock()
        self._closed = False

    async def _request(self, url: str, *, max_bytes: int | None = None) -> WebResponse:
        async with self._request_lock:
            if self._closed:
                raise WebError("closed")
            if self.request_count >= self.policy.max_requests:
                raise WebError("request_limit")
            remaining = self.policy.max_total_bytes - self.bytes_read
            if remaining <= 0:
                raise WebError("body_limit")
            parsed = urlsplit(url)
            origin = f"{parsed.scheme}://{parsed.netloc}"
            delay = self._next_request.get(origin, 0) - time.monotonic()
            if delay > 0:
                await anyio.sleep(delay)
            self.request_count += 1
            self._next_request[origin] = time.monotonic() + max(
                self.policy.min_interval_seconds, self._crawl_delay.get(origin, 0)
            )
            response = await self.transport.get(
                url,
                max_bytes=min(
                    self.policy.max_response_bytes,
                    remaining,
                    (
                        max_bytes
                        if max_bytes is not None
                        else self.policy.max_response_bytes
                    ),
                ),
                timeout_seconds=self.policy.timeout_seconds,
            )
            if len(response.body) > min(
                self.policy.max_response_bytes,
                remaining,
                max_bytes if max_bytes is not None else self.policy.max_response_bytes,
            ):
                raise WebError("body_limit")
            self.bytes_read += len(response.body)
            if (
                response.headers.get("content-encoding", "identity").lower()
                != "identity"
            ):
                raise WebError("unsupported_content")
            return response

    async def _follow(
        self, url: str, *, robots: bool, max_bytes: int | None = None
    ) -> tuple[str, WebResponse]:
        current = validate_url(url, self.policy.allowed_domains)
        for count in range(self.policy.max_redirects + 1):
            if robots:
                await self._check_robots(current)
            response = await self._request(current, max_bytes=max_bytes)
            if response.status not in {301, 302, 303, 307, 308}:
                return current, response
            if count == self.policy.max_redirects:
                raise WebError("redirect_limit")
            location = response.headers.get("location")
            if not location:
                raise WebError("invalid_redirect")
            target = validate_url(
                urljoin(current, location), self.policy.allowed_domains
            )
            if (
                urlsplit(current).scheme == "https"
                and urlsplit(target).scheme != "https"
            ):
                raise WebError("unsafe_redirect")
            current = target
        raise WebError("redirect_limit")

    async def _check_robots(self, url: str) -> None:
        parsed = urlsplit(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin not in self._robots:
            _, response = await self._follow(
                origin + "/robots.txt", robots=False, max_bytes=64_000
            )
            if response.status in {404, 410}:
                self._robots[origin] = None
            elif response.status == 200:
                text, _ = _decode(response)
                parser = RobotFileParser()
                parser.parse(text.splitlines())
                self._robots[origin] = parser
                rate = parser.request_rate("AgenticTemplateResearch")
                self._crawl_delay[origin] = max(
                    float(parser.crawl_delay("AgenticTemplateResearch") or 0),
                    rate.seconds / rate.requests if rate and rate.requests > 0 else 0,
                )
                self._next_request[origin] = max(
                    self._next_request.get(origin, 0),
                    time.monotonic() + self._crawl_delay[origin],
                )
            else:
                raise WebError("robots_unavailable")
        rules = self._robots[origin]
        if rules is not None and not rules.can_fetch("AgenticTemplateResearch", url):
            raise WebError("robots_denied")

    async def fetch(self, url: str) -> FetchedPage:
        """Retrieve one page; reject failures without reflecting untrusted error bodies."""
        try:
            with anyio.fail_after(self.policy.timeout_seconds):
                final_url, response = await self._follow(url, robots=True)
                if response.status != 200:
                    raise WebError("http_error")
                html, content_type = _decode(response)
                if content_type not in {
                    "text/html",
                    "application/xhtml+xml",
                    "text/plain",
                }:
                    raise WebError("unsupported_content")
                return FetchedPage(
                    url=final_url,
                    title=extract_title(html) if content_type != "text/plain" else "",
                    text=(
                        normalize_text(html)
                        if content_type != "text/plain"
                        else html.strip()
                    ),
                    content_hash=hash_content(response.body),
                    retrieved_at=self.clock(),
                    links=(
                        extract_links(
                            html,
                            final_url,
                            self.policy.allowed_domains,
                            max_links=self.policy.max_links,
                        )
                        if content_type != "text/plain"
                        else []
                    ),
                    content_type=content_type,
                    byte_count=len(response.body),
                )
        except WebError:
            raise
        except TimeoutError:
            raise WebError("timeout") from None
        except Exception:
            raise WebError("fetch_failed") from None

    async def sitemap(self, url: str) -> list[str]:
        """Discover scoped sitemap loc entries using the same retrieval budgets."""
        try:
            with anyio.fail_after(self.policy.timeout_seconds):
                final_url, response = await self._follow(url, robots=True)
                if response.status != 200:
                    raise WebError("http_error")
                text, content_type = _decode(response)
                if content_type not in {"application/xml", "text/xml"}:
                    raise WebError("unsupported_content")
                return discover_sitemap(
                    text,
                    final_url,
                    self.policy.allowed_domains,
                    max_links=self.policy.max_links,
                )
        except WebError:
            raise
        except TimeoutError:
            raise WebError("timeout") from None
        except Exception:
            raise WebError("fetch_failed") from None

    async def aclose(self) -> None:
        """Close the per-run transport after caller tasks complete or are cancelled."""
        self._closed = True
        await self.transport.aclose()

    async def __aenter__(self) -> Self:
        if self._closed:
            raise WebError("closed")
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.aclose()
