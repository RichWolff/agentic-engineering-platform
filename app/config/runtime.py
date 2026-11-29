"""Collect the independent environment settings at one composition point."""

from pydantic import BaseModel, ConfigDict, Field

from app.config.artifacts import ArtifactSettings
from app.config.history import HistorySettings
from app.config.models import ModelSettings


class AppSettings(BaseModel):
    """Compose explicit overrides or read each component's environment prefix."""

    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    model: ModelSettings = Field(default_factory=ModelSettings)
    history: HistorySettings = Field(default_factory=HistorySettings)
    artifacts: ArtifactSettings = Field(default_factory=ArtifactSettings)
