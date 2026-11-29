"""Expose process liveness without invoking external services."""

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.contracts.health import HealthResponse, ReadyResponse

router = APIRouter(tags=["operations"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Report process liveness; this does not assert downstream readiness."""
    return HealthResponse(status="ok")


@router.get("/", include_in_schema=False)
def index() -> RedirectResponse:
    """Guide a browser opening the service root to its interactive API docs."""
    return RedirectResponse(url="/docs", status_code=307)


@router.get("/ready", response_model=ReadyResponse)
def ready(request: Request) -> ReadyResponse:
    """Check configured schema readiness without contacting model providers."""
    selected = request.app.state.research_service
    if request.app.state.startup_failed or (
        selected is not None and not selected.repository.is_ready()
    ):
        raise HTTPException(status_code=503, detail="state_unavailable")
    return ReadyResponse(status="ready")
