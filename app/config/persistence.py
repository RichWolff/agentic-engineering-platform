"""Explicit external operational-state settings, separate from run history."""

from pathlib import Path
from typing import Self

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

from app.contracts.runtime import ErrorCode
from app.runtime.errors import RuntimeFailure


class PersistenceSettings(BaseSettings):
    """Choose an external SQLite root/project or explicit PostgreSQL URL."""

    model_config = SettingsConfigDict(
        env_prefix="SCAFFOLD_STATE_", extra="forbid", hide_input_in_errors=True
    )
    enabled: bool = False
    root: Path | None = None
    project: str | None = Field(default=None, pattern=r"^[a-z0-9][a-z0-9-]{0,63}$")
    database_url: SecretStr | None = Field(default=None, exclude=True, repr=False)

    @model_validator(mode="after")
    def explicit_location(self) -> Self:
        """Enabling state requires a deliberate destination, with no repo default."""
        if (
            self.enabled
            and self.database_url is None
            and (
                self.root is None or not self.root.is_absolute() or self.project is None
            )
        ):
            raise ValueError("state requires an explicit URL or absolute root/project")
        return self

    def url(self, *, repository_root: Path) -> str:
        """Resolve the chosen URL without connecting or creating directories."""
        if not self.enabled:
            raise RuntimeFailure(ErrorCode.INVALID_CONFIG)
        if self.database_url is not None:
            try:
                parsed = make_url(self.database_url.get_secret_value())
            except Exception:
                raise RuntimeFailure(ErrorCode.INVALID_CONFIG) from None
            if parsed.get_backend_name() == "postgresql":
                return parsed.set(drivername="postgresql+psycopg").render_as_string(
                    hide_password=False
                )
            if parsed.get_backend_name() != "sqlite" or parsed.database is None:
                raise RuntimeFailure(ErrorCode.INVALID_CONFIG)
            if parsed.database == ":memory:":
                return self.database_url.get_secret_value()
            path = Path(parsed.database)
        elif self.root is not None and self.project is not None:
            path = self.root / self.project / "state.sqlite3"
        else:
            raise RuntimeFailure(ErrorCode.INVALID_CONFIG)
        resolved = path.resolve()
        if (
            not path.is_absolute()
            or resolved.is_relative_to(repository_root.resolve())
            or any(
                (parent / ".git").is_file() or (parent / ".git/HEAD").is_file()
                for parent in resolved.parents
            )
        ):
            raise RuntimeFailure(ErrorCode.INVALID_CONFIG)
        return "sqlite+pysqlite:///" + str(resolved)
