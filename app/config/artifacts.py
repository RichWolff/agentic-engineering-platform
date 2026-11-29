"""User-selected external artifact storage, disabled by default."""

from pathlib import Path
from typing import Self

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class ArtifactSettings(BaseSettings):
    """Configure where a project's generated files live, independently of Git."""

    model_config = SettingsConfigDict(env_prefix="SCAFFOLD_ARTIFACTS_", extra="forbid")
    enabled: bool = False
    root: Path | None = None
    project: str | None = Field(default=None, pattern=r"^[a-z0-9][a-z0-9-]{0,63}$")

    @model_validator(mode="after")
    def explicit_storage(self) -> Self:
        """Require a deliberate location and namespace before any write."""
        if self.enabled and (
            self.root is None or not self.root.is_absolute() or self.project is None
        ):
            raise ValueError("enabled artifacts require an absolute root and project")
        return self
