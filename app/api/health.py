"""Expose process liveness without invoking external services."""

from fastapi import APIRouter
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
def ready() -> ReadyResponse:
    """Report core service readiness without contacting optional model providers."""
    return ReadyResponse(status="ready")
