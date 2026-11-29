"""Documentation boundaries for logical research phases and composed I/O calls."""

from pydantic import Field, HttpUrl

from app.contracts.records import Record
from app.contracts.research import ExtractedClaim, ResearchRequest, SourceDocument


class ResearchPlan(Record):
    """Describe the actual plan_research return object without executing it."""

    strategy: str
    objective: str
    seeds: list[str]
    allowed_domains: list[str]
    max_pages: int
    max_depth: int


class CollectedSources(Record):
    """Document the workflow-owned crawl boundary, not a model-visible tool."""

    documents: list[SourceDocument]


class VerificationInput(Record):
    """Provide candidate claims and the only snapshots allowed to support them."""

    claims: list[ExtractedClaim]
    documents: list[SourceDocument]


class ReportInput(Record):
    """Describe the evidence handed to workflow-owned report assembly."""

    request: ResearchRequest
    documents: list[SourceDocument]
    claims: list[ExtractedClaim]


class FetchInput(Record):
    """Pass one URL to a fetcher with a separately administrator-composed policy."""

    url: HttpUrl


class ArtifactSaveInput(Record):
    """Document sanitized caller text; storage settings stay outside the request."""

    content: str
    media_type: str = Field(default="text/plain", min_length=1)
