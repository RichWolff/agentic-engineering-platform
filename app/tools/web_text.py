"""Extract bounded text and scoped links without executing untrusted content."""

import hashlib
from html.parser import HTMLParser
import re
from urllib.parse import urljoin
from defusedxml import ElementTree
from defusedxml.common import DefusedXmlException

from app.tools.web_network import WebError, validate_url


class _HTMLContent(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.text: list[str] = []
        self.title: list[str] = []
        self.links: list[str] = []
        self.ignored: list[str] = []
        self.in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.ignored:
            self.ignored.append(tag)
            return
        if tag in {"script", "style", "noscript", "template", "svg"}:
            self.ignored.append(tag)
        elif tag == "title":
            self.in_title = True
        elif tag == "a":
            self.links.extend(
                value for key, value in attrs if key == "href" and value is not None
            )

    def handle_endtag(self, tag: str) -> None:
        if self.ignored:
            if tag in self.ignored:
                self.ignored = self.ignored[: self.ignored.index(tag)]
            return
        if tag == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.ignored:
            return
        self.text.append(data)
        if self.in_title:
            self.title.append(data)


def _parse(html: str) -> _HTMLContent:
    parser = _HTMLContent()
    parser.feed(html)
    parser.close()
    return parser


def normalize_text(html: str) -> str:
    """Remove markup and active/hidden blocks; keep remaining words as untrusted data."""
    return re.sub(r"\s+", " ", " ".join(_parse(html).text)).strip()


def extract_title(html: str) -> str:
    """Read a short document title without using markup as instructions."""
    return re.sub(r"\s+", " ", " ".join(_parse(html).title)).strip()[:512]


def extract_links(
    html: str, base_url: str, allowed_domains: tuple[str, ...], *, max_links: int = 100
) -> list[str]:
    """Canonicalize, scope and deduplicate hyperlinks; ignore unsupported targets."""
    links: list[str] = []
    for href in _parse(html).links:
        try:
            link = validate_url(urljoin(base_url, href), allowed_domains)
        except WebError:
            continue
        if link not in links and link != base_url:
            links.append(link)
        if len(links) >= max_links:
            break
    return links


def discover_sitemap(
    xml: str, base_url: str, allowed_domains: tuple[str, ...], *, max_links: int = 100
) -> list[str]:
    """Read bounded XML loc entries; DTDs/entities and external XML resolution are forbidden."""
    if (
        len(xml.encode("utf-8")) > 1_000_000
        or "<!DOCTYPE" in xml.upper()
        or "<!ENTITY" in xml.upper()
    ):
        raise WebError("unsafe_sitemap")
    try:
        document = ElementTree.fromstring(xml)
    except ElementTree.ParseError, DefusedXmlException:
        raise WebError("invalid_sitemap") from None
    links: list[str] = []
    for element in document.iter():
        if element.tag.rsplit("}", 1)[-1] != "loc" or not element.text:
            continue
        try:
            url = validate_url(urljoin(base_url, element.text.strip()), allowed_domains)
        except WebError:
            continue
        if url not in links:
            links.append(url)
        if len(links) >= max_links:
            break
    return links


def chunk_text(text: str, *, max_chars: int = 4000, overlap: int = 200) -> list[str]:
    """Split text into bounded, overlapping character windows deterministically."""
    if max_chars <= 0 or overlap < 0 or overlap >= max_chars:
        raise ValueError("chunk size must exceed a nonnegative overlap")
    chunks: list[str] = []
    start = 0
    while start < len(text):
        chunks.append(text[start : start + max_chars])
        if start + max_chars >= len(text):
            break
        start += max_chars - overlap
    return chunks


def hash_content(content: bytes) -> str:
    """Identify raw source bytes using a stable SHA-256 digest."""
    return hashlib.sha256(content).hexdigest()
