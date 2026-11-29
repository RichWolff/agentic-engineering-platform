"""Keep default suites deterministic while allowing local transport fixtures."""

import pytest
from pydantic_ai import models


@pytest.fixture(autouse=True)
def disable_live_models(monkeypatch: pytest.MonkeyPatch) -> None:
    """Deny real inference; SDK test/function models remain available offline."""
    monkeypatch.setattr(models, "ALLOW_MODEL_REQUESTS", False)
