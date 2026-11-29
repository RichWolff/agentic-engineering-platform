"""Collect the independent environment settings at one composition point."""

from pydantic import BaseModel, ConfigDict, Field

from app.config.artifacts import ArtifactSettings
from app.config.history import HistorySettings
from app.config.models import ModelSettings
from app.config.persistence import PersistenceSettings
from app.config.profiles import ModelProfiles
from app.integrations.mcp.search import MCPSearchConfig


class AppSettings(BaseModel):
    """Compose explicit overrides or read each component's environment prefix."""

    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    state: PersistenceSettings = Field(default_factory=PersistenceSettings)
    profiles: ModelProfiles = Field(default_factory=ModelProfiles)
    research_profile: str | None = None
    search: MCPSearchConfig | None = None
    model: ModelSettings = Field(default_factory=ModelSettings)
    history: HistorySettings = Field(default_factory=HistorySettings)
    artifacts: ArtifactSettings = Field(default_factory=ArtifactSettings)

    def selected_model(self) -> ModelSettings:
        """Resolve an explicit named profile or the explicit single-model settings."""
        return (
            self.profiles.get(self.research_profile).settings
            if self.research_profile
            else self.model
        )
