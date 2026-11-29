"""Bounded research requests and source-backed reports shared by API and CLI."""

from typing import Literal
from urllib.parse import urlsplit
from uuid import UUID

from pydantic import AwareDatetime, Field, HttpUrl, model_validator

from app.contracts.artifacts import ArtifactRef
from app.contracts.records import Record


class ResearchRequest(Record):
    """Select an objective, explicit seeds, and conservative execution limits."""

    objective: str = Field(min_length=3, max_length=5000)
    seed_urls: list[HttpUrl] = Field(min_length=1, max_length=10)
    allowed_domains: tuple[str, ...] = Field(default=(), max_length=10)
    max_pages: int = Field(default=5, ge=1, le=20)
    max_depth: int = Field(default=1, ge=0, le=3)
    max_bytes: int = Field(default=500_000, ge=1000, le=5_000_000)
    timeout_seconds: float = Field(default=30, gt=0, le=120)
    max_concurrency: int = Field(default=2, ge=1, le=4)
    use_model: bool = False
    use_sitemap: bool = True

    @model_validator(mode="after")
    def derive_seed_scope(self) -> "ResearchRequest":
        """Keep the minimal request useful without extending beyond seed hosts."""
        if not self.allowed_domains:
            domains = tuple(
                dict.fromkeys(
                    urlsplit(str(url)).hostname or "" for url in self.seed_urls
                )
            )
            object.__setattr__(self, "allowed_domains", domains)
        return self


class SourceDocument(Record):
    """A normalized retrieved snapshot used to validate every reported quote."""

    id: str = Field(min_length=1)
    url: str
    title: str
    text: str = Field(max_length=1_000_000)
    content_hash: str = Field(pattern=r"^[0-9a-f]{64}$")
    retrieved_at: AwareDatetime
    artifact: ArtifactRef | None = None


class ExtractedClaim(Record):
    """One verbatim statement with its source identity and supporting quote."""

    text: str = Field(min_length=1, max_length=1000)
    source_id: str = Field(min_length=1)
    quote: str = Field(min_length=1, max_length=1000)


class Extraction(Record):
    """Structured output for native analysis or a bounded model-driven skill."""

    claims: list[ExtractedClaim] = Field(default_factory=list, max_length=40)


class DocumentAnalysisInput(Record):
    """Reuse evidence extraction on supplied snapshots without another connector."""

    objective: str = Field(min_length=3)
    documents: list[SourceDocument] = Field(max_length=20)


class SnapshotComparison(Record):
    """Identify source additions/removals and content changes by stable identity."""

    added: list[str]
    removed: list[str]
    changed: list[str]


class SnapshotComparisonInput(Record):
    """Compare two explicitly supplied sets of retrieved documents."""

    previous: list[SourceDocument]
    current: list[SourceDocument]


class SourceReference(Record):
    """Cite retrieval metadata and an optional normalized-snapshot artifact."""

    id: str
    url: str
    title: str
    retrieved_at: AwareDatetime
    content_hash: str
    excerpts: list[str]
    artifact: ArtifactRef | None = None


class ResearchMetrics(Record):
    """Separate measured retrieval/tool work from claims about model accuracy."""

    pages: int = Field(ge=0)
    bytes_received: int = Field(ge=0)
    model_requests: int = Field(default=0, ge=0)
    tool_calls: int = Field(default=0, ge=0)


class ResearchReport(Record):
    """Persist cited, validated quotes and explicit omissions/uncertainty."""

    schema_version: Literal["1.0"] = "1.0"
    run_id: UUID
    objective: str
    mode: Literal["extractive", "model-double", "model"]
    sources: list[SourceReference]
    claims: list[ExtractedClaim]
    summary: str
    uncertainty: list[str]
    omissions: list[str]
    metrics: ResearchMetrics
    artifact: ArtifactRef | None = None


class CrawlInput(Record):
    """Bind a validated plan's request into the crawl skill."""

    request: ResearchRequest


class CrawlResult(Record):
    """Checkpoint retrieved snapshots, content bytes and explicit omissions."""

    documents: list[SourceDocument]
    bytes_received: int = Field(ge=0)
    omissions: list[str]


class EvidenceVerificationInput(Record):
    """Verify candidate claims against the exact snapshots supplied to the run."""

    claims: list[ExtractedClaim]
    documents: list[SourceDocument]


class VerifiedEvidence(Record):
    """Only a nonempty list of source-supported quotes reaches report generation."""

    claims: list[ExtractedClaim] = Field(min_length=1, max_length=40)
