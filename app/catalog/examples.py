"""Stable schema-valid handoff fixtures and source/consumer guidance, without I/O."""

from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from uuid import UUID

from pydantic import HttpUrl, JsonValue

from app.agents.research import EvidenceResult
from app.catalog.contracts import ReportInput
from app.contracts.artifacts import ArtifactRef
from app.contracts.schedules import ScheduleSpec, ScheduleResult
from app.contracts.research import SnapshotComparison
from app.contracts.research import (
    CrawlResult,
    ResearchMetrics,
    ResearchReport,
    ResearchRequest,
    SourceDocument,
    SourceReference,
    VerifiedEvidence,
)
from app.integrations.synthetic import InProcessEvents, SyntheticData, SyntheticPlatform
from app.skills.research import analyze_documents, plan_research, verify_claims


@dataclass(frozen=True)
class ReferenceExample:
    """Explain a boundary, its concrete fixture and actual implementation owner."""

    source: str
    consumers: str
    failures: str
    context: str
    request: JsonValue
    response: JsonValue


def reference_examples() -> dict[str, ReferenceExample]:
    """Build deterministic data from real pure skills and validated contracts.

    These fixtures do not invoke a website workflow, artifact writer, provider or
    synthetic adapter lifecycle. External artifact URIs illustrate a user-chosen
    location only. Fixed timestamps and IDs make generated references reproducible.
    """
    text = "Python APIs use typed contracts."
    document = SourceDocument(
        id="source-1",
        url="https://fixture.example/",
        title="Typed APIs",
        text=text,
        content_hash=sha256(text.encode()).hexdigest(),
        retrieved_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    request = ResearchRequest(
        objective="Find typed Python APIs",
        seed_urls=[HttpUrl("https://fixture.example/")],
    )
    claims = analyze_documents(request.objective, [document])
    verified = VerifiedEvidence(claims=verify_claims(claims, [document]))
    extracted = EvidenceResult(mode="extractive", claims=claims)
    crawl = CrawlResult(
        documents=[document], bytes_received=len(text.encode()), omissions=[]
    )
    identifier = UUID("00000000-0000-0000-0000-000000000001")
    artifact = ArtifactRef(
        id=identifier,
        uri="file:///srv/agent-artifacts/demo/artifacts/00000000-0000-0000-0000-000000000001",
        media_type="application/json",
        size_bytes=1024,
    )
    report = ResearchReport(
        run_id=identifier,
        objective=request.objective,
        mode="extractive",
        sources=[
            SourceReference(
                id=document.id,
                url=document.url,
                title=document.title,
                retrieved_at=document.retrieved_at,
                content_hash=document.content_hash,
                excerpts=[claim.quote for claim in claims],
            )
        ],
        claims=claims,
        summary=text + " [source-1]",
        uncertainty=["Exact quotes do not independently establish truth."],
        omissions=[],
        metrics=ResearchMetrics(pages=1, bytes_received=len(text.encode())),
        artifact=artifact,
    )
    source = document.model_dump(mode="json")
    typed_request = request.model_dump(mode="json")
    evidence: list[JsonValue] = [claim.model_dump(mode="json") for claim in claims]
    examples = {
        "research.plan": ReferenceExample(
            source="app/skills/research.py:plan_research",
            consumers="ResearchService's fixed plan phase; direct native callers.",
            failures="Pydantic ValidationError rejects an invalid ResearchRequest before planning.",
            context="This native skill returns a plan only. ResearchService stores the plan and request together as a checkpoint.",
            request=typed_request,
            response=plan_research(request),
        ),
        "research.crawl": ReferenceExample(
            source="app/workflows/research.py:ResearchService._retrieve (private fetch phase)",
            consumers="ResearchService extraction, verification and report checkpoints.",
            failures="WebError includes blocked_domain, unsafe_address, robots_denied, body_limit and timeout; workflow failure exposes a safe RuntimeFailure category.",
            context="CrawlInput is the actual fetch-phase binding. The service supplies the fetcher, policy and optional trusted MCP search adapter; the request cannot choose them.",
            request={"request": typed_request},
            response=crawl.model_dump(mode="json"),
        ),
        "research.collect": ReferenceExample(
            source="app/agents/research.py:collect_evidence and evidence_registry",
            consumers="The explicit Pydantic AI evidence agent; no other SDK tools are selected.",
            failures="Tool selection raises permission_denied or schema_drift; SDK request/tool budgets and deadlines bound the run.",
            context="The SDK argument object is empty. ResearchDependencies supplies the objective and selected snapshots out of band; model arguments cannot replace them.",
            request={},
            response={"claims": evidence},
        ),
        "research.extract": ReferenceExample(
            source="app/agents/research.py:extract_evidence",
            consumers="ResearchService's extraction phase and direct supplied-document analysis.",
            failures="Typed input validation, SDK UsageLimitExceeded and deadline TimeoutError stop execution; exact-quote verification rejects unsupported model claims.",
            context="This fixture uses native lexical extraction with zero model requests. An explicitly injected model uses the same supplied evidence and bounded registry; TestModel demonstrates wiring only.",
            request={"objective": request.objective, "documents": [source]},
            response=extracted.model_dump(mode="json"),
        ),
        "research.verify": ReferenceExample(
            source="app/skills/research.py:verify_claims via ResearchService's private verify phase",
            consumers="The report phase, after checking every claim against the supplied source text.",
            failures="Unsupported claims raise ValueError; the workflow maps it to step_failed. VerifiedEvidence rejects an empty verified list.",
            context="The schema describes actual phase bindings and wrapped output. The pure verify_claims helper itself returns the verified list.",
            request={"claims": evidence, "documents": [source]},
            response=verified.model_dump(mode="json"),
        ),
        "research.report": ReferenceExample(
            source="app/workflows/research.py:ResearchService._execute (private report closure)",
            consumers="The run repository, HTTP/CLI research result, and optional completed-run history.",
            failures="Invalid checkpoint contracts, disabled required artifact storage or storage I/O failures stop the report step; public failure remains a safe runtime category.",
            context="The closure captures the validated objective and run ID. Its three actual dependency bindings are shown below. This is not a public standalone report callable.",
            request=ReportInput(
                fetched=crawl, extraction=extracted, verified=verified
            ).model_dump(mode="json"),
            response=report.model_dump(mode="json"),
        ),
        "website.research": ReferenceExample(
            source="app/workflows/research.py:ResearchService.run and create_research_service",
            consumers="app/api/research.py routes and app/cli.py research commands.",
            failures="RuntimeFailure reports invalid_state, schema_drift, timeout, budget_exceeded, cancelled or step_failed without raw connector errors. Recovery/resume uses persisted checkpoints.",
            context="Trusted composition supplies persistence, external artifact root and optional provider/search. This JSON is an illustrative contract fixture, not a performed crawl or live-model result.",
            request=typed_request,
            response=report.model_dump(mode="json"),
        ),
        "web.fetch": ReferenceExample(
            source="app/tools/web.py:PublicWebFetcher.fetch",
            consumers="ResearchService's bounded crawl; other explicitly composed native workflows.",
            failures="WebError exposes unsafe_url, blocked_domain, unsafe_address, robots_denied, unsupported_content, body_limit or timeout without remote bodies.",
            context="The URL alone grants no access. A separately composed WebPolicy controls exact domains, public DNS pinning, robots and transport/byte budgets. This metadata does not register an SDK tool.",
            request={"url": document.url},
            response={
                **{
                    key: value
                    for key, value in source.items()
                    if key in {"url", "title", "text", "content_hash", "retrieved_at"}
                },
                "links": [],
                "content_type": "text/html",
                "byte_count": len(text.encode()),
            },
        ),
        "artifact.save": ReferenceExample(
            source="app/artifacts/store.py:ArtifactStore.write_text",
            consumers="ResearchService source/report archival and other explicitly composed workflows.",
            failures="Disabled storage returns null without writing. Unsafe repo-local/symlink locations raise ValueError; filesystem failures raise OSError. The research report phase requires enabled storage.",
            context="Callers sanitize content and users choose an external root/project. The example URI and size are illustrative; generation writes no artifact and includes no user configuration.",
            request={"content": text, "media_type": "text/plain"},
            response=artifact.model_copy(
                update={"media_type": "text/plain", "size_bytes": len(text.encode())}
            ).model_dump(mode="json"),
        ),
    }
    schedule = ScheduleSpec(id="example-watch", enabled=True, request=request)
    scheduled = ScheduleResult(
        tick_run_id=UUID("00000000-0000-0000-0000-000000000002"),
        schedule_id=schedule.id,
        schedule_version=schedule.version,
        bucket_start=datetime(2026, 1, 1, tzinfo=UTC),
        config_digest="b" * 64,
        changes=SnapshotComparison(added=[document.id], removed=[], changed=[]),
        report=report,
    )
    examples["schedule.tick"] = ReferenceExample(
        source="app/workflows/schedules.py:tick",
        consumers="Explicit CLI schedule tick or trusted caller with an injected UTC clock.",
        failures="Disabled config, same-version selection drift, active/failed bucket replay and invalid clocks fail without automatic retries.",
        context="Illustrative schema-valid successful tick; the config hash is synthetic, no task ran. Enablement is explicit, config versions select comparison baselines, and no background timer or external notification connector is installed.",
        request=schedule.model_dump(mode="json"),
        response=scheduled.model_dump(mode="json"),
    )
    for adapter in (SyntheticPlatform(), SyntheticData(), InProcessEvents()):
        examples[adapter.metadata.id] = ReferenceExample(
            source=f"app/integrations/synthetic.py:{type(adapter).__name__}",
            consumers="Trusted application composition and contract tests for capability-specific platform/data/event ports.",
            failures="IntegrationError uses disabled before explicit enablement, not_connected before start, unapproved for disabled writes, and bounded not_found/idempotency_conflict/limit_exceeded categories.",
            context="The request example is adapter metadata and response is lifecycle health, not a universal execute API. Search/read/query/write/event interfaces remain separate. No real external connector or outbound message is included.",
            request=adapter.metadata.model_dump(mode="json"),
            response={"status": "closed", "synthetic": True},
        )
    return examples
