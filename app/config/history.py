"""User-owned external history settings; disabled until explicitly configured."""

from pathlib import Path
from typing import Self

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class HistorySettings(BaseSettings):
    """Select an external root, project namespace, and positive retention period."""

    model_config = SettingsConfigDict(
        env_prefix="SCAFFOLD_HISTORY_", extra="forbid", hide_input_in_errors=True
    )
    enabled: bool = False
    root: Path | None = None
    project: str | None = Field(default=None, pattern=r"^[a-z0-9][a-z0-9-]{0,63}$")
    retention_days: int = Field(default=30, gt=0)

    @model_validator(mode="after")
    def explicit_storage(self) -> Self:
        """Require an absolute, explicit location and project when enabled."""
        if self.enabled and (
            self.root is None or not self.root.is_absolute() or self.project is None
        ):
            raise ValueError(
                "enabled history requires an absolute root and project namespace"
            )
        return self
