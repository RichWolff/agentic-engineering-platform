"""Documentation boundaries for logical research phases and composed I/O calls."""

from pydantic import Field, HttpUrl

from app.contracts.records import Record
from app.agents.research import EvidenceResult
from app.contracts.research import CrawlResult, VerifiedEvidence


class ResearchPlan(Record):
    """Describe the actual plan_research return object without executing it."""

    strategy: str
    objective: str
    seeds: list[str]
    allowed_domains: list[str]
    max_pages: int
    max_depth: int


class ReportInput(Record):
    """Match the report closure's three actual checkpoint input bindings.

    ResearchService captures the validated request and run identity separately.
    This contract documents phase data; it does not expose a public report API.
    """

    fetched: CrawlResult
    extraction: EvidenceResult
    verified: VerifiedEvidence


class FetchInput(Record):
    """Pass one URL to a fetcher with a separately administrator-composed policy."""

    url: HttpUrl


class ArtifactSaveInput(Record):
    """Document sanitized caller text; storage settings stay outside the request."""

    content: str
    media_type: str = Field(default="text/plain", min_length=1)
