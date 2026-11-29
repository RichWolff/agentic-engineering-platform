"""Expose the reference service through typed, local application endpoints."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, Query, Request
from fastapi.responses import Response

from app.contracts.research import ResearchReport, ResearchRequest
from app.contracts.runtime import RunSnapshot
from app.workflows.research import ResearchService

router = APIRouter(tags=["research"])


def service(request: Request) -> ResearchService:
    """Require explicitly configured external storage for execution."""
    selected: ResearchService | None = request.app.state.research_service
    if selected is None:
        raise HTTPException(status_code=503, detail="not_configured")
    return selected


@router.post("/research", response_model=ResearchReport)
async def research(
    data: ResearchRequest,
    request: Request,
    idempotency_key: Annotated[str | None, Header(max_length=200)] = None,
) -> ResearchReport:
    """Run the bounded research workflow, or replay the same idempotent result."""
    return await service(request).run(data, idempotency_key=idempotency_key)


@router.get("/runs", response_model=list[RunSnapshot])
def runs(
    request: Request, limit: Annotated[int, Query(ge=1, le=100)] = 20
) -> list[RunSnapshot]:
    """Inspect recent local runs; this service has no multi-user authorization."""
    return service(request).repository.list(limit=limit)


@router.get("/runs/{run_id}", response_model=RunSnapshot)
def inspect_run(run_id: UUID, request: Request) -> RunSnapshot:
    """Read one persisted request, status, checkpoints, metrics and artifacts."""
    return service(request).repository.get(run_id)


@router.post("/runs/{run_id}/resume", response_model=ResearchReport)
async def resume(run_id: UUID, request: Request) -> ResearchReport:
    """Explicitly recover an interrupted worker after verifying it has stopped."""
    return await service(request).resume(run_id)


@router.post("/runs/{run_id}/cancel", response_model=RunSnapshot)
async def cancel(run_id: UUID, request: Request) -> RunSnapshot:
    """Cancel a queued run or this process's owned active execution."""
    selected = service(request)
    await selected.cancel(run_id)
    return selected.repository.get(run_id)


@router.get("/artifacts/{artifact_id}")
def artifact(artifact_id: UUID, request: Request) -> Response:
    """Download one external artifact by UUID, never by a caller-supplied path."""
    return Response(
        service(request).resources.artifacts.read(artifact_id),
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": f'attachment; filename="{artifact_id}.bin"',
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.get("/capabilities")
def capabilities() -> list[dict[str, object]]:
    """Inspect offline built-in metadata without approving or enabling tools."""
    from app.catalog import build_catalog

    return [item.model_dump(mode="json") for item in build_catalog().list()]
