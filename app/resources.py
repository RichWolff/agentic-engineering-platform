"""Wire optional model, history, and artifact adapters for an explicitly composed workflow."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from app.artifacts.store import ArtifactStore
from app.config.models import build_model
from app.config.runtime import AppSettings
from app.memory.store import HistoryStore

if TYPE_CHECKING:
    from pydantic_ai.models import Model


@dataclass(frozen=True)
class Resources:
    """Explicit dependencies a caller can pass into a workflow or agent.

    Construction sends no model request and writes no files. The workflow caller
    owns any provider client shutdown; stores write only when explicitly used.
    """

    model: Model | None
    history: HistoryStore
    artifacts: ArtifactStore


def create_resources(settings: AppSettings, *, repository_root: Path) -> Resources:
    """Compose selected adapters without sending a model request or starting a workflow."""
    history = HistoryStore(settings.history, repository_root=repository_root)
    artifacts = ArtifactStore(settings.artifacts, repository_root=repository_root)
    return Resources(
        model=build_model(settings.model) if settings.model.provider else None,
        history=history,
        artifacts=artifacts,
    )
