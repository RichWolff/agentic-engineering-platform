"""Share safe CLI failures and explicit operational-state access."""

from collections.abc import Iterator
from contextlib import contextmanager
import json
from pathlib import Path

import typer

from app.config.persistence import PersistenceSettings
from app.integrations.errors import IntegrationError
from app.persistence.repository import RunRepository
from app.runtime.errors import RuntimeFailure


@contextmanager
def safe_errors() -> Iterator[None]:
    """Print fixed machine-readable categories without private exception values."""
    try:
        yield
    except (ValueError, OSError, RuntimeFailure, IntegrationError) as error:
        code = (
            error.code
            if isinstance(error, (RuntimeFailure, IntegrationError))
            else "invalid_request"
        )
        code = "permission_denied" if code == "unapproved" else code
        typer.echo(json.dumps({"error": {"code": code}}), err=True)
        raise typer.Exit(2) from None


def open_repository(
    root: Path, settings: PersistenceSettings | None = None
) -> RunRepository:
    """Open explicitly selected local state without migrating or choosing a default."""
    settings = (
        settings
        if settings is not None and settings.enabled
        else PersistenceSettings(
            enabled=True, root=root, project="research", database_url=None
        )
    )
    return RunRepository(
        settings.url(repository_root=Path(__file__).resolve().parents[2])
    )
