"""Compose one bounded website-research flow with recoverable typed checkpoints."""

import asyncio
from collections.abc import Callable, Mapping
import hashlib
from pathlib import Path
from typing import Protocol, runtime_checkable
from urllib.parse import urlsplit, urlunsplit
from uuid import UUID

from pydantic import JsonValue

from app.agents.research import EvidenceResult, extract_evidence
from app.config.artifacts import ArtifactSettings
from app.config.history import HistorySettings
from app.config.models import ModelSettings
from app.config.persistence import PersistenceSettings
from app.config.runtime import AppSettings
from app.integrations.mcp.search import MCPSearch
from app.contracts.research import (
    CrawlInput,
    CrawlResult,
    DocumentAnalysisInput,
    EvidenceVerificationInput,
    ResearchMetrics,
    ResearchReport,
    ResearchRequest,
    SourceDocument,
    SourceReference,
    VerifiedEvidence,
)
from app.contracts.runtime import (
    DependencyBinding,
    ErrorCode,
    ExecutionLimits,
    RunStatus,
    StepSpec,
)
from app.fixtures.website import pages as bundled_pages
from app.persistence.repository import RunRepository
from app.resources import Resources, create_resources
from app.runtime.errors import RuntimeFailure
from app.runtime.steps import StepTask, execute_steps
from app.skills.research import plan_research, rank_text, verify_claims
from app.tools.web import (
    Fetcher,
    FixtureTransport,
    PublicWebFetcher,
    WebError,
    WebPolicy,
    WebResponse,
    validate_url,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
VERSION = "1.0.0"


@runtime_checkable
class ManagedFetcher(Fetcher, Protocol):
    """Own crawl resources when the injected retrieval port exposes a lifecycle."""

    async def aclose(self) -> None:
        """Release only resources acquired by this crawl."""
        ...


@runtime_checkable
class SitemapFetcher(Fetcher, Protocol):
    """Optionally discover a bounded sitemap through the same retrieval policy."""

    async def sitemap(self, url: str) -> list[str]:
        """Retrieve scoped sitemap entries without another connector."""
        ...


class URLSearch(Protocol):
    """Optional explicitly configured search; returned URLs remain untrusted."""

    async def search(self, objective: str) -> list[str]:
        """Return candidate URLs; the native fetch guard still decides access."""
        ...


class ResearchService:
    """Coordinate a fixed read/evidence/report slice rather than a general engine."""

    def __init__(
        self,
        repository: RunRepository,
        resources: Resources,
        *,
        fetcher_factory: Callable[[ResearchRequest], Fetcher],
        fixture: bool = False,
        search: URLSearch | None = None,
        model_selection: dict[str, JsonValue] | None = None,
    ) -> None:
        self.repository = repository
        self.resources = resources
        self.fetcher_factory = fetcher_factory
        self.fixture = fixture
        self.search = search
        self.selection: dict[str, JsonValue] = {
            "model": model_selection or {},
            "search": (
                dict(search.snapshot())
                if isinstance(search, MCPSearch)
                else (type(search).__name__ if search is not None else None)
            ),
        }
        self._active: dict[UUID, asyncio.Task[object]] = {}

    async def _retrieve(self, request: ResearchRequest) -> CrawlResult:
        fetcher = self.fetcher_factory(request)
        try:
            omissions: list[str] = []
            queue = [
                (validate_url(str(url), request.allowed_domains), 0)
                for url in request.seed_urls
            ]
            if self.search is None:
                omissions.append(
                    "Optional search/browser provider is not configured; discovery uses seeds and links."
                )
            else:
                for url in (await self.search.search(request.objective))[:100]:
                    try:
                        queue.append((validate_url(url, request.allowed_domains), 0))
                    except WebError:
                        omissions.append("An out-of-scope search result was ignored.")
            documents: list[SourceDocument] = []
            visited: set[str] = set()
            hashes: set[str] = set()
            received = 0
            if request.use_sitemap and isinstance(fetcher, SitemapFetcher):
                origin = urlsplit(str(request.seed_urls[0]))
                sitemap = urlunsplit(
                    (origin.scheme, origin.netloc, "/sitemap.xml", "", "")
                )
                try:
                    queue.extend(
                        (url, 1)
                        for url in (await fetcher.sitemap(sitemap))[:100]
                        if request.max_depth >= 1
                    )
                except WebError:
                    omissions.append(
                        "No usable scoped sitemap was available; link discovery remains active."
                    )
            while queue and len(visited) < request.max_pages:
                batch: list[tuple[str, int]] = []
                while queue and len(batch) < min(
                    request.max_concurrency, request.max_pages - len(visited)
                ):
                    url, depth = queue.pop(0)
                    canonical = validate_url(url, request.allowed_domains)
                    if canonical in visited:
                        continue
                    visited.add(canonical)
                    batch.append((canonical, depth))
                if not batch:
                    continue

                async def fetch_one(url: str) -> JsonValue:
                    try:
                        return (await fetcher.fetch(url)).model_dump(mode="json")
                    except WebError as error:
                        return {"failure": error.code}

                fetched = await asyncio.gather(*(fetch_one(url) for url, _ in batch))
                from app.tools.web import FetchedPage

                for (_, depth), payload in zip(batch, fetched, strict=True):
                    if isinstance(payload, dict) and "failure" in payload:
                        omissions.append(
                            "A page was omitted: " + str(payload["failure"])
                        )
                        continue
                    page = FetchedPage.model_validate(payload)
                    received += page.byte_count
                    if received > request.max_bytes:
                        raise WebError("body_limit")
                    canonical = validate_url(page.url, request.allowed_domains)
                    if page.content_hash in hashes:
                        omissions.append("Duplicate content was omitted.")
                        continue
                    hashes.add(page.content_hash)
                    documents.append(
                        SourceDocument(
                            id="source-"
                            + hashlib.sha256(canonical.encode()).hexdigest()[:16],
                            url=canonical,
                            title=page.title,
                            text=page.text,
                            content_hash=page.content_hash,
                            retrieved_at=page.retrieved_at,
                        )
                    )
                    if depth < request.max_depth:
                        links = sorted(
                            page.links,
                            key=lambda link: (
                                -rank_text(request.objective, link),
                                link,
                            ),
                        )
                        queue.extend((link, depth + 1) for link in links[:100])
            if queue:
                omissions.append(
                    "Page/depth budgets limited discovery; this is not a complete website inventory."
                )
            if not documents:
                raise ValueError("no usable evidence")
            return CrawlResult(
                documents=documents, bytes_received=received, omissions=omissions
            )
        finally:
            if isinstance(fetcher, ManagedFetcher):
                await fetcher.aclose()

    def configuration_snapshot(self, request: ResearchRequest) -> dict[str, JsonValue]:
        """Freeze nonsecret selections and budgets for idempotency and recovery."""
        limits = ExecutionLimits(
            max_steps=5,
            max_concurrency=request.max_concurrency,
            timeout_seconds=request.timeout_seconds,
            max_tool_calls=2,
            max_model_requests=3,
            max_tokens=10_000,
        )
        return {
            "fixture": self.fixture,
            "limits": limits.model_dump(mode="json"),
            "workflow_version": VERSION,
            "search_configured": self.search is not None,
            "selection": self.selection,
        }

    async def run(
        self, request: ResearchRequest, *, idempotency_key: str | None = None
    ) -> ResearchReport:
        """Validate scope, persist immutable input/config, and run or replay a result."""
        for url in request.seed_urls:
            validate_url(str(url), request.allowed_domains)
        if request.use_model and not self.fixture and self.resources.model is None:
            raise ValueError("model is not configured")
        configuration = self.configuration_snapshot(request)
        limits = ExecutionLimits.model_validate(configuration["limits"])
        snapshot = self.repository.create(
            workflow_id="website.research",
            workflow_version=VERSION,
            request=request.model_dump(mode="json"),
            configuration=configuration,
            idempotency_key=idempotency_key,
        )
        if (
            snapshot.configuration.get("fixture") != self.fixture
            or snapshot.configuration.get("selection") != self.selection
        ):
            raise RuntimeFailure(ErrorCode.SCHEMA_DRIFT)
        if snapshot.status == RunStatus.SUCCEEDED:
            if not isinstance(snapshot.output, dict):
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            return ResearchReport.model_validate(snapshot.output["report"])
        if snapshot.status != RunStatus.QUEUED:
            raise RuntimeFailure(ErrorCode.INVALID_STATE)
        return await self._execute(
            snapshot.id, ResearchRequest.model_validate(snapshot.request), limits
        )

    async def resume(self, run_id: UUID) -> ResearchReport:
        """Explicitly recover a stopped worker's checkpoints; do not steal local work."""
        if run_id in self._active:
            raise RuntimeFailure(ErrorCode.INVALID_STATE)
        snapshot = self.repository.get(run_id)
        if (
            snapshot.workflow_id != "website.research"
            or snapshot.workflow_version != VERSION
        ):
            raise RuntimeFailure(ErrorCode.SCHEMA_DRIFT)
        if (
            snapshot.configuration.get("fixture") != self.fixture
            or snapshot.configuration.get("selection") != self.selection
        ):
            raise RuntimeFailure(ErrorCode.SCHEMA_DRIFT)
        if snapshot.status == RunStatus.SUCCEEDED:
            if not isinstance(snapshot.output, dict):
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            return ResearchReport.model_validate(snapshot.output["report"])
        self.repository.recover(run_id)
        request = ResearchRequest.model_validate(snapshot.request)
        limits = ExecutionLimits.model_validate(snapshot.configuration["limits"])
        return await self._execute(run_id, request, limits)

    async def cancel(self, run_id: UUID) -> None:
        """Cancel this process's active task, or a queued run; never imply remote kill."""
        task = self._active.get(run_id)
        if task is not None:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        else:
            state = self.repository.get(run_id)
            if state.status == RunStatus.RUNNING:
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            self.repository.cancel(run_id)

    async def _execute(
        self, run_id: UUID, request: ResearchRequest, limits: ExecutionLimits
    ) -> ResearchReport:
        async def plan(_: Mapping[str, JsonValue]) -> JsonValue:
            return {
                "request": request.model_dump(mode="json"),
                "plan": plan_research(request),
            }

        async def fetch(inputs: Mapping[str, JsonValue]) -> JsonValue:
            return (
                await self._retrieve(CrawlInput.model_validate(dict(inputs)).request)
            ).model_dump(mode="json")

        async def extract(inputs: Mapping[str, JsonValue]) -> JsonValue:
            data = DocumentAnalysisInput.model_validate(dict(inputs))
            model = self.resources.model if request.use_model else None
            result = await extract_evidence(
                data.objective,
                data.documents,
                model=model,
                fixture=self.fixture,
                limits=limits,
            )
            return result.model_dump(mode="json")

        async def verify(inputs: Mapping[str, JsonValue]) -> JsonValue:
            data = EvidenceVerificationInput.model_validate(dict(inputs))
            claims = verify_claims(data.claims, data.documents)
            return VerifiedEvidence(claims=claims).model_dump(mode="json")

        async def report(inputs: Mapping[str, JsonValue]) -> JsonValue:
            data = CrawlResult.model_validate(inputs["fetched"])
            result = EvidenceResult.model_validate(inputs["extraction"])
            verified = VerifiedEvidence.model_validate(inputs["verified"])
            archived = [
                document.model_copy(
                    update={
                        "artifact": self.resources.artifacts.write_text(document.text)
                    }
                )
                for document in data.documents
            ]
            citations = [
                SourceReference(
                    id=document.id,
                    url=document.url,
                    title=document.title,
                    retrieved_at=document.retrieved_at,
                    content_hash=document.content_hash,
                    excerpts=[
                        claim.quote
                        for claim in verified.claims
                        if claim.source_id == document.id
                    ],
                    artifact=document.artifact,
                )
                for document in archived
            ]
            output = ResearchReport(
                run_id=run_id,
                objective=request.objective,
                mode=result.mode,
                sources=citations,
                claims=verified.claims,
                summary="\n".join(
                    claim.text + " [" + claim.source_id + "]"
                    for claim in verified.claims
                ),
                uncertainty=(
                    [
                        "Claims are exact retrieved quotes, not independently established truth.",
                        "The deterministic fixture demonstrates orchestration, not live-model accuracy.",
                    ]
                    if self.fixture
                    else [
                        "Extraction uses lexical relevance and exact quotes; completeness and semantic truth are not established."
                    ]
                ),
                omissions=data.omissions,
                metrics=ResearchMetrics(
                    pages=len(data.documents),
                    bytes_received=data.bytes_received,
                    model_requests=result.model_requests,
                    tool_calls=result.tool_calls,
                ),
            )
            artifact = self.resources.artifacts.write_bytes(
                output.model_dump_json(indent=2).encode(), media_type="application/json"
            )
            if artifact is None:
                raise ValueError("artifact storage is disabled")
            return output.model_copy(update={"artifact": artifact}).model_dump(
                mode="json"
            )

        tasks = [
            StepTask(StepSpec(id="plan", capability_id="research.plan"), plan),
            StepTask(
                StepSpec(
                    id="fetch",
                    capability_id="research.crawl",
                    depends_on=("plan",),
                    bindings={
                        "request": DependencyBinding(
                            step_id="plan", output_path=("request",)
                        )
                    },
                    timeout_seconds=request.timeout_seconds,
                    side_effect="read",
                ),
                fetch,
            ),
            StepTask(
                StepSpec(
                    id="extract",
                    capability_id="research.extract",
                    depends_on=("plan", "fetch"),
                    bindings={
                        "objective": DependencyBinding(
                            step_id="plan", output_path=("request", "objective")
                        ),
                        "documents": DependencyBinding(
                            step_id="fetch", output_path=("documents",)
                        ),
                    },
                    timeout_seconds=request.timeout_seconds,
                ),
                extract,
            ),
            StepTask(
                StepSpec(
                    id="verify",
                    capability_id="research.verify",
                    depends_on=("fetch", "extract"),
                    bindings={
                        "documents": DependencyBinding(
                            step_id="fetch", output_path=("documents",)
                        ),
                        "claims": DependencyBinding(
                            step_id="extract", output_path=("claims",)
                        ),
                    },
                ),
                verify,
            ),
            StepTask(
                StepSpec(
                    id="report",
                    capability_id="research.report",
                    depends_on=("fetch", "extract", "verify"),
                    bindings={
                        "fetched": DependencyBinding(step_id="fetch"),
                        "extraction": DependencyBinding(step_id="extract"),
                        "verified": DependencyBinding(step_id="verify"),
                    },
                    side_effect="write",
                ),
                report,
            ),
        ]
        task = asyncio.current_task()
        if task is not None:
            self._active[run_id] = task
        try:
            with self.resources.history.record(
                "website.research:" + str(run_id), request.model_dump(mode="json")
            ) as capture:
                outputs = await execute_steps(
                    tasks,
                    run_id=run_id,
                    repository=self.repository,
                    limits=limits,
                    finalize_run=False,
                )
                result = ResearchReport.model_validate(outputs["report"])
                references = [
                    source.artifact
                    for source in result.sources
                    if source.artifact is not None
                ]
                if result.artifact is not None:
                    references.append(result.artifact)
                self.repository.finish(
                    run_id,
                    {"report": result.model_dump(mode="json")},
                    artifacts=references,
                )
                capture.output = {
                    "run_id": str(run_id),
                    "artifact": (
                        result.artifact.model_dump(mode="json")
                        if result.artifact
                        else None
                    ),
                }
                return result
        finally:
            self._active.pop(run_id, None)

    async def aclose(self) -> None:
        """Release the owned database; per-crawl HTTP transports close in finally."""
        self.repository.close()


def create_research_service(
    state_root: Path,
    *,
    fixture: bool = False,
    fixture_pages: Mapping[str, str] | None = None,
    settings: AppSettings | None = None,
    search: URLSearch | None = None,
) -> ResearchService:
    """Opt into external storage and compose the reference application explicitly.

    Fixture mode ignores provider/DB environment credentials and uses only local
    SQLite plus bundled/injected website data. No model or public website call
    occurs until an explicitly requested live workflow uses the selected ports.
    """
    root = state_root.resolve()
    if not state_root.is_absolute() or root.is_relative_to(REPOSITORY_ROOT):
        raise ValueError("state root must be absolute and external")
    if fixture:
        selected = AppSettings(
            state=PersistenceSettings(
                enabled=True, root=root, project="research", database_url=None
            ),
            model=ModelSettings(provider=None, model=None, api_key=None, base_url=None),
            history=HistorySettings(
                enabled=True, root=root, project="research", retention_days=30
            ),
            artifacts=ArtifactSettings(enabled=True, root=root, project="research"),
        )
        persistence = PersistenceSettings(
            enabled=True, root=root, project="research", database_url=None
        )
    else:
        selected = settings or AppSettings()
        overrides: dict[str, object] = {}
        if (
            "history" not in selected.model_fields_set
            and not selected.history.model_fields_set
        ):
            overrides["history"] = HistorySettings(
                enabled=True, root=root, project="research"
            )
        if (
            "artifacts" not in selected.model_fields_set
            and not selected.artifacts.model_fields_set
        ):
            overrides["artifacts"] = ArtifactSettings(
                enabled=True, root=root, project="research"
            )
        selected = selected.model_copy(update=overrides)
        configured = selected.state
        persistence = (
            configured
            if configured.enabled
            else PersistenceSettings(
                enabled=True, root=root, project="research", database_url=None
            )
        )
    if not selected.artifacts.enabled:
        raise ValueError("report artifact storage must be enabled")
    selected = selected.model_copy(update={"model": selected.selected_model()})
    if search is None and selected.search is not None and not fixture:
        search = MCPSearch(selected.search)
    resources = create_resources(selected, repository_root=REPOSITORY_ROOT)
    repository = RunRepository(persistence.url(repository_root=REPOSITORY_ROOT))
    repository.migrate()
    content = dict(fixture_pages) if fixture_pages is not None else bundled_pages()

    def fetcher(request: ResearchRequest) -> Fetcher:
        policy = WebPolicy(
            allowed_domains=request.allowed_domains,
            max_response_bytes=min(request.max_bytes, 1_000_000),
            max_total_bytes=request.max_bytes,
            max_requests=request.max_pages * 4 + 8,
            timeout_seconds=min(request.timeout_seconds, 10),
            min_interval_seconds=0 if fixture else 0.1,
        )
        if not fixture:
            return PublicWebFetcher(policy)
        responses: dict[str, str | WebResponse] = {
            url: (
                WebResponse(
                    status=200,
                    headers={"content-type": "application/xml"},
                    body=value.encode(),
                )
                if url.endswith(".xml")
                else value
            )
            for url, value in content.items()
        }
        return PublicWebFetcher(policy, transport=FixtureTransport(responses))

    return ResearchService(
        repository,
        resources,
        fetcher_factory=fetcher,
        fixture=fixture,
        search=search,
        model_selection={
            "profile": selected.research_profile,
            "provider": selected.model.provider,
            "model": selected.model.model,
            "base_url": (
                str(selected.model.base_url) if selected.model.base_url else None
            ),
        },
    )
