"""Protect the liveness response against invalid boundary records."""

import pytest
from pydantic import ValidationError

from app.contracts.health import HealthResponse


def test_health_rejects_unknown_authority_fields() -> None:
    """Liveness cannot silently imply downstream readiness or approval."""
    with pytest.raises(ValidationError, match="Extra inputs"):
        HealthResponse.model_validate({"status": "ok", "database_ready": True})


def test_health_rejects_an_undefined_status() -> None:
    """Callers cannot expand the public status vocabulary accidentally."""
    with pytest.raises(ValidationError):
        HealthResponse.model_validate({"status": "ready"})
