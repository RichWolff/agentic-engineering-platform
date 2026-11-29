"""Keep default suites deterministic while allowing local transport fixtures."""

import os

import pytest
from pydantic_ai import models


@pytest.fixture(autouse=True)
def disable_live_models(monkeypatch: pytest.MonkeyPatch) -> None:
    """Deny real inference; SDK test/function models remain available offline."""
    for name in tuple(os.environ):
        if name.startswith(("AGENT_", "SCAFFOLD_")) or name in {
            "OPENAI_API_KEY",
            "ANTHROPIC_API_KEY",
            "AZURE_OPENAI_API_KEY",
        }:
            monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(models, "ALLOW_MODEL_REQUESTS", False)
