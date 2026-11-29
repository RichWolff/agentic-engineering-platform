"""Choose external operational state without implicit repo-local databases."""

from pathlib import Path

import pytest
from pydantic import SecretStr, ValidationError

from app.config.persistence import PersistenceSettings
from app.runtime.errors import RuntimeFailure


def test_state_disabled_by_default_and_requires_explicit_location(
    tmp_path: Path,
) -> None:
    """Startup does not guess a database location or create files."""
    settings = PersistenceSettings()
    assert not settings.enabled
    with pytest.raises(RuntimeFailure):
        settings.url(repository_root=tmp_path)
    with pytest.raises(ValidationError):
        PersistenceSettings(enabled=True)
    assert list(tmp_path.iterdir()) == []


def test_sqlite_location_is_external_and_namespaced(tmp_path: Path) -> None:
    """Project state remains external even through a symlink to the checkout."""
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    settings = PersistenceSettings(
        enabled=True, root=tmp_path / "external", project="sample"
    )
    assert settings.url(repository_root=checkout).endswith(
        "/external/sample/state.sqlite3"
    )
    assert list(tmp_path.iterdir()) == [checkout]
    with pytest.raises(RuntimeFailure):
        PersistenceSettings(
            enabled=True, root=checkout / "state", project="sample"
        ).url(repository_root=checkout)
    alias = tmp_path / "alias"
    alias.symlink_to(checkout, target_is_directory=True)
    with pytest.raises(RuntimeFailure):
        PersistenceSettings(enabled=True, root=alias / "state", project="sample").url(
            repository_root=checkout
        )


def test_database_credentials_are_not_serialized(tmp_path: Path) -> None:
    """An explicitly selected PostgreSQL URL stays out of repr and dumps."""
    settings = PersistenceSettings(
        enabled=True,
        database_url=SecretStr(
            "postgresql://sample:synthetic-password@localhost/sample"
        ),
    )
    assert settings.url(repository_root=tmp_path).startswith("postgresql+psycopg://")
    assert "synthetic-password" not in settings.model_dump_json()
    assert "synthetic-password" not in repr(settings)
