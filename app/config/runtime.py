"""Collect the independent environment settings at one composition point."""

from pydantic import BaseModel, Field

from app.config.artifacts import ArtifactSettings
from app.config.history import HistorySettings
from app.config.models import ModelSettings


class AppSettings(BaseModel):
    """Compose explicit overrides or read each component's environment prefix."""

    model: ModelSettings = Field(default_factory=ModelSettings)
    history: HistorySettings = Field(default_factory=HistorySettings)
    artifacts: ArtifactSettings = Field(default_factory=ArtifactSettings)
