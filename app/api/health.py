"""Expose process liveness without invoking external services."""

from fastapi import APIRouter

from app.contracts.health import HealthResponse

router = APIRouter(tags=["operations"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Report process liveness; this does not assert downstream readiness."""
    return HealthResponse(status="ok")
