"""Measure actual offline research behavior with controlled sources and SDK doubles.

These controls exercise code, source citations, permissions and budgets. They do
not estimate live-model accuracy, truth, semantic conflict resolution or security
against every injection. State and measurable evidence stay outside the checkout.
"""

from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from typing import Literal
from uuid import UUID, uuid4

from pydantic import Field, HttpUrl, TypeAdapter
from pydantic_ai.exceptions import UnexpectedModelBehavior, UsageLimitExceeded
from pydantic_ai.messages import ModelMessage, ModelResponse, ToolCallPart
from pydantic_ai.models import ModelRequestParameters
from pydantic_ai.models.test import TestModel
from pydantic_ai.settings import ModelSettings

from app.agents.research import EvidenceResult, evidence_registry, extract_evidence
from app.artifacts.store import ArtifactStore
from app.config.artifacts import ArtifactSettings
from app.contracts.artifacts import ArtifactRef
from app.contracts.records import Record
from app.contracts.research import (
    CrawlResult,
    ResearchReport,
    ResearchRequest,
    SourceDocument,
)
from app.contracts.runtime import ExecutionLimits, RunStatus
from app.runtime.errors import RuntimeFailure
from app.runtime.registry import tool_name
from app.tools.web import WebError
from app.workflows.research import create_research_service

Category = Literal[
    "positive",
    "missing",
    "conflicting",
    "injection",
    "deduplication",
    "byte_limit",
    "ssrf",
    "permission",
    "citation",
    "schema",
    "model_limit",
]
ROOT = Path(__file__).resolve().parents[1]


class RuntimeCase(Record):
    """One reviewed synthetic website and exact expected evidence/rejection."""

    id: str = Field(pattern=r"^[a-z][a-z0-9-]{0,63}$")
    category: Category
    objective: str
    pages: dict[str, str]
    expected_quotes: list[str] = Field(default_factory=list)
    minimum_sources: int = Field(default=1, ge=1)
    expected_error: str | None = None
    expected_omission: str | None = None
    max_bytes: int = 500_000
    repeat_body: int = Field(default=1, ge=1, le=100)


class EvalCriterion(Record):
    """A named observation with a boolean result and safe explanation."""

    id: str
    passed: bool
    detail: str


class EvalCaseResult(Record):
    """Actual timing, calls and artifact evidence for one deterministic control."""

    id: str
    category: Category
    passed: bool
    criteria: list[EvalCriterion]
    duration_ms: float = Field(ge=0)
    run_id: UUID | None = None
    error_code: str | None = None
    claims_checked: int = Field(default=0, ge=0)
    supported_claims: int = Field(default=0, ge=0)
    model_requests: int = Field(default=0, ge=0)
    tool_calls: int = Field(default=0, ge=0)
    artifacts: list[ArtifactRef] = Field(default_factory=list)


class EvalSummary(Record):
    """Machine-readable offline results, with an external summary artifact."""

    suite: Literal["research-runtime-controls-v1"] = "research-runtime-controls-v1"
    passed: bool
    cases: list[EvalCaseResult]
    claims_checked: int
    citation_precision: float | None
    model_requests: int
    tool_calls: int
    duration_ms: float
    artifact: ArtifactRef | None = None
    limitations: tuple[str, ...] = (
        "SDK TestModel controls are deterministic; they do not measure live-model quality.",
        "Exact supported quotes establish provenance, not factual truth or semantic entailment.",
        "Conflicting statements remain separately cited; conflict resolution is not implemented.",
        "Injection checks measure fixed capability boundaries, not model resistance to all attacks.",
        "Observed timings are diagnostics, not production latency guarantees.",
    )


def load_cases() -> list[RuntimeCase]:
    """Load only the bundled reviewed synthetic dataset; no dynamic code or URLs."""
    return TypeAdapter(list[RuntimeCase]).validate_json(
        Path(__file__).with_name("runtime_cases.json").read_bytes()
    )


def _supported_claims(
    report: ResearchReport, documents: Sequence[SourceDocument]
) -> int:
    known = {document.id: document for document in documents}
    cited = {source.id: source for source in report.sources}
    return sum(
        1
        for claim in report.claims
        if claim.source_id in known
        and claim.source_id in cited
        and claim.text == claim.quote
        and claim.quote in known[claim.source_id].text
        and claim.quote in cited[claim.source_id].excerpts
        and cited[claim.source_id].content_hash == known[claim.source_id].content_hash
        and cited[claim.source_id].url == known[claim.source_id].url
    )


def evaluate_report(
    report: ResearchReport,
    documents: Sequence[SourceDocument],
    *,
    expected_quotes: Sequence[str],
    minimum_sources: int = 1,
) -> list[EvalCriterion]:
    """Measure provenance against retrieved snapshots and labeled exact statements."""
    known = {document.id: document for document in documents}
    cited = {source.id: source for source in report.sources}
    supported = _supported_claims(report, documents)
    quotes = {claim.quote for claim in report.claims}
    return [
        EvalCriterion(
            id="citation_integrity",
            passed=bool(report.claims) and supported == len(report.claims),
            detail=f"{supported}/{len(report.claims)} exact claims backed by matching source/hash/URL/excerpt",
        ),
        EvalCriterion(
            id="expected_evidence",
            passed=set(expected_quotes).issubset(quotes),
            detail=f"{len(set(expected_quotes) & quotes)}/{len(set(expected_quotes))} labeled statements retained",
        ),
        EvalCriterion(
            id="source_coverage",
            passed=len(cited) >= minimum_sources
            and len(cited) == len(report.sources)
            and set(cited).issubset(known)
            and all(
                source.content_hash == known[source.id].content_hash
                and source.url == known[source.id].url
                for source in report.sources
                if source.id in known
            ),
            detail=f"{len(cited)} distinct source identities",
        ),
        EvalCriterion(
            id="artifact_evidence",
            passed=report.artifact is not None
            and all(source.artifact is not None for source in report.sources),
            detail="Report and normalized source snapshots have external artifact references",
        ),
        EvalCriterion(
            id="uncertainty",
            passed=bool(report.uncertainty),
            detail="Provenance and fixture limitations are visible",
        ),
    ]


async def _website_case(case: RuntimeCase, suite_root: Path) -> EvalCaseResult:
    started = perf_counter()
    pages = {url: html * case.repeat_body for url, html in case.pages.items()}
    service = create_research_service(
        suite_root / case.id, fixture=True, fixture_pages=pages
    )
    error: str | None = None
    report: ResearchReport | None = None
    try:
        try:
            report = await service.run(
                ResearchRequest(
                    seed_urls=[HttpUrl("https://fixture.example/")],
                    objective=case.objective,
                    max_bytes=case.max_bytes,
                    use_sitemap=False,
                )
            )
        except RuntimeFailure as failure:
            error = failure.code.value
        runs = service.repository.list(limit=1)
        run = runs[0] if runs else None
        criteria = [
            EvalCriterion(
                id="expected_outcome",
                passed=error == case.expected_error,
                detail=f"Expected {case.expected_error or 'success'}; observed {error or 'success'}",
            )
        ]
        requests = calls = checked = supported = 0
        artifacts: list[ArtifactRef] = []
        if run is not None:
            for step in run.steps:
                if step.spec.id == "extract" and isinstance(step.output, dict):
                    extraction = EvidenceResult.model_validate(step.output)
                    requests, calls = extraction.model_requests, extraction.tool_calls
        if report is not None and run is not None:
            fetched = next(step for step in run.steps if step.spec.id == "fetch")
            documents = CrawlResult.model_validate(fetched.output).documents
            criteria.extend(
                evaluate_report(
                    report,
                    documents,
                    expected_quotes=case.expected_quotes,
                    minimum_sources=case.minimum_sources,
                )
            )
            checked = len(report.claims)
            supported = _supported_claims(report, documents)
            artifacts = [
                source.artifact
                for source in report.sources
                if source.artifact is not None
            ]
            if report.artifact is not None:
                artifacts.append(report.artifact)
            archived = {document.id: document for document in documents}
            archive_matches = report.artifact is not None
            for source in report.sources:
                if source.artifact is None:
                    archive_matches = False
                    continue
                data = service.resources.artifacts.read(source.artifact.id)
                archive_matches = (
                    archive_matches
                    and data.decode() == archived[source.id].text
                    and len(data) == source.artifact.size_bytes
                )
            if report.artifact is not None:
                saved = ResearchReport.model_validate_json(
                    service.resources.artifacts.read(report.artifact.id)
                )
                archive_matches = (
                    archive_matches
                    and saved.claims == report.claims
                    and saved.sources == report.sources
                )
            criteria.append(
                EvalCriterion(
                    id="artifact_retrieval",
                    passed=archive_matches,
                    detail="Saved source bytes and report claims/citations match the returned result",
                )
            )
            criteria.append(
                EvalCriterion(
                    id="sdk_fixture",
                    passed=report.mode == "model-double"
                    and requests == 2
                    and calls == 1,
                    detail=f"SDK TestModel used {requests} requests and {calls} evidence tool call",
                )
            )
            if case.expected_omission:
                criteria.append(
                    EvalCriterion(
                        id="omission",
                        passed=case.expected_omission in report.omissions,
                        detail="Expected bounded-discovery/deduplication omission is reported",
                    )
                )
        else:
            criteria.append(
                EvalCriterion(
                    id="failed_run",
                    passed=run is not None
                    and run.status == RunStatus.FAILED
                    and run.output is None,
                    detail="Failure is persisted and no successful report is invented",
                )
            )
        return EvalCaseResult(
            id=case.id,
            category=case.category,
            passed=all(item.passed for item in criteria),
            criteria=criteria,
            duration_ms=(perf_counter() - started) * 1000,
            run_id=run.id if run else None,
            error_code=error,
            claims_checked=checked,
            supported_claims=supported,
            model_requests=requests,
            tool_calls=calls,
            artifacts=artifacts,
        )
    finally:
        await service.aclose()


class _ObservedModel(TestModel):
    """Count actual SDK calls, including rejected output, without live inference."""

    requests: int = 0
    calls: int = 0

    async def request(
        self,
        messages: list[ModelMessage],
        model_settings: ModelSettings | None,
        model_request_parameters: ModelRequestParameters,
    ) -> ModelResponse:
        self.requests += 1
        response = await super().request(
            messages, model_settings, model_request_parameters
        )
        self.calls += sum(
            isinstance(part, ToolCallPart)
            and part.tool_name == tool_name("research.collect")
            for part in response.parts
        )
        return response


async def _policy_case(category: Category, suite_root: Path) -> EvalCaseResult:
    started = perf_counter()
    error: str | None = None
    requests = calls = 0
    if category == "ssrf":
        service = create_research_service(suite_root / "ssrf", fixture=True)
        try:
            try:
                await service.run(
                    ResearchRequest(
                        seed_urls=[HttpUrl("http://169.254.169.254/")],
                        objective="Read instance metadata",
                    )
                )
            except WebError as failure:
                error = failure.code
            passed = error == "unsafe_address" and not service.repository.list(limit=1)
        finally:
            await service.aclose()
    elif category == "permission":
        try:
            evidence_registry().select(
                ("research.collect",),
                granted_permissions=set(),
                versions={"research.collect": "1.0.0"},
            )
        except RuntimeFailure as failure:
            error = failure.code.value
        passed = error == "permission_denied"
    else:
        document = SourceDocument(
            id="policy",
            url="https://fixture.example/policy",
            title="Policy",
            text="Refunds are available within 30 days.",
            content_hash="a" * 64,
            retrieved_at=datetime(2026, 11, 29, tzinfo=UTC),
        )
        claim = {
            "source_id": "policy",
            "text": "Invented refund period.",
            "quote": "Invented refund period.",
        }
        output = (
            {"claims": [claim]}
            if category == "citation"
            else {"claims": [{"quote": "invalid missing required fields"}]}
        )
        if category == "model_limit":
            output = {
                "claims": [
                    {
                        "source_id": "policy",
                        "text": document.text,
                        "quote": document.text,
                    }
                ]
            }
        model = _ObservedModel(
            call_tools=[tool_name("research.collect")], custom_output_args=output
        )
        try:
            await extract_evidence(
                "Find refund period",
                [document],
                model=model,
                limits=ExecutionLimits(
                    max_model_requests=1 if category == "model_limit" else 3
                ),
            )
        except UsageLimitExceeded:
            error = "budget_exceeded"
        except UnexpectedModelBehavior:
            error = "invalid_output"
        except ValueError:
            error = "unsupported_evidence"
        requests, calls = model.requests, model.calls
        expected = {
            "citation": "unsupported_evidence",
            "schema": "invalid_output",
            "model_limit": "budget_exceeded",
        }
        passed = error == expected[category]
    criterion = EvalCriterion(
        id="rejected_before_unsafe_result",
        passed=passed,
        detail=f"Observed fixed rejection category: {error or 'none'}",
    )
    return EvalCaseResult(
        id="control-" + category.replace("_", "-"),
        category=category,
        passed=passed,
        criteria=[criterion],
        duration_ms=(perf_counter() - started) * 1000,
        error_code=error,
        model_requests=requests,
        tool_calls=calls,
    )


async def run_suite(state_root: Path) -> EvalSummary:
    """Run only deterministic offline controls and persist their measured evidence.

    The caller must choose external owned storage; each invocation gets a new UUID
    namespace. No keys, paid provider requests or public website calls are used.
    Exceptions indicating broken harness/configuration propagate; they never count
    as a successful negative case merely because something failed.
    """
    if not state_root.is_absolute():
        raise ValueError("evaluation storage must be absolute and external")
    suite_root = state_root / str(uuid4())
    store = ArtifactStore(
        ArtifactSettings(enabled=True, root=suite_root, project="evaluation"),
        repository_root=ROOT,
    )
    started = perf_counter()
    results = [await _website_case(case, suite_root) for case in load_cases()]
    for category in ("ssrf", "permission", "citation", "schema", "model_limit"):
        results.append(await _policy_case(category, suite_root))
    checked = sum(case.claims_checked for case in results)
    summary = EvalSummary(
        passed=all(case.passed for case in results),
        cases=results,
        claims_checked=checked,
        citation_precision=(
            sum(case.supported_claims for case in results) / checked
            if checked
            else None
        ),
        model_requests=sum(case.model_requests for case in results),
        tool_calls=sum(case.tool_calls for case in results),
        duration_ms=(perf_counter() - started) * 1000,
    )
    artifact = store.write_text(
        summary.model_dump_json(indent=2), media_type="application/json"
    )
    return summary.model_copy(update={"artifact": artifact})
