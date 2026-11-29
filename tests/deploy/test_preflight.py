"""Check actual disposable SQLite preflight and consistent backup semantics."""

from contextlib import closing
from pathlib import Path
import sqlite3

import pytest

from deploy.preflight import backup_state, check_state, migrate_state
from deploy.local import DeploymentError


def test_fresh_and_prior_schema_are_checked_backed_up_and_migrated(
    tmp_path: Path,
) -> None:
    """Preflight observes old state without modifying it and backs it up consistently."""
    state = tmp_path / "state"
    backups = tmp_path / "backups"
    assert check_state(state)["revision"] is None
    assert not state.exists()
    from app.persistence.repository import RunRepository

    db = state / "research" / "state.sqlite3"
    repository = RunRepository("sqlite+pysqlite:///" + str(db))
    repository.migrate("0001_initial")
    repository.close()
    assert check_state(state)["revision"] == "0001_initial"
    backup = backup_state(state, backups)
    assert backup is not None
    assert migrate_state(state)["revision"] == "0002_artifacts"
    with closing(sqlite3.connect(backups / backup)) as connection:
        assert (
            connection.execute("SELECT version_num FROM alembic_version").fetchone()[0]
            == "0001_initial"
        )


def test_divergent_schema_fails_before_mutation(tmp_path: Path) -> None:
    """A future/unknown database revision is an explicit operator recovery case."""
    state = tmp_path / "state"
    migrate_state(state)
    path = state / "research" / "state.sqlite3"
    with closing(sqlite3.connect(path)) as connection:
        connection.execute("UPDATE alembic_version SET version_num='unknown_revision'")
        connection.commit()
    with pytest.raises(DeploymentError, match="incompatible_schema"):
        migrate_state(state)
    with closing(sqlite3.connect(path)) as connection:
        assert (
            connection.execute("SELECT version_num FROM alembic_version").fetchone()[0]
            == "unknown_revision"
        )


@pytest.mark.parametrize("operation", ["schema", "check", "backup", "migrate"])
def test_preflight_cli_prints_safe_structured_results(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    operation: str,
) -> None:
    """Fixed helper operations never need user shell commands or configuration dumps."""
    import json
    import sys
    from deploy.preflight import main

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "preflight",
            operation,
            "--state-root",
            str(tmp_path / "state"),
            "--backup-root",
            str(tmp_path / "backups"),
        ],
    )
    assert main() == 0
    result = json.loads(capsys.readouterr().out)
    assert "error" not in result


@pytest.mark.parametrize("case", ["unrelated", "empty_revision", "multiple_revisions"])
def test_unrelated_or_ambiguous_sqlite_is_rejected_before_migration(
    tmp_path: Path, case: str
) -> None:
    """A database path alone is not evidence that the state belongs to this application."""
    state = tmp_path / "state"
    (state / "research").mkdir(parents=True)
    with closing(sqlite3.connect(state / "research/state.sqlite3")) as connection:
        if case == "unrelated":
            connection.execute("CREATE TABLE unrelated(data TEXT)")
        else:
            connection.execute("CREATE TABLE alembic_version(version_num TEXT)")
            if case == "multiple_revisions":
                connection.executemany(
                    "INSERT INTO alembic_version VALUES (?)",
                    [("0001_initial",), ("0002_artifacts",)],
                )
        connection.commit()
    with pytest.raises(DeploymentError, match="incompatible_schema"):
        check_state(state)


def test_preflight_cli_sanitizes_corrupt_database_failures(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Raw SQLite errors and private file contents never enter command output."""
    import json
    import sys
    from deploy.preflight import main

    state = tmp_path / "private-state"
    (state / "research").mkdir(parents=True)
    (state / "research/state.sqlite3").write_text("synthetic-private-do-not-echo")
    monkeypatch.setattr(sys, "argv", ["preflight", "check", "--state-root", str(state)])
    assert main() == 2
    assert json.loads(capsys.readouterr().out) == {"error": "storage_unavailable"}


def test_preflight_requires_external_canonical_paths(tmp_path: Path) -> None:
    """Relative or symlinked storage cannot redirect a trusted helper to other data."""
    with pytest.raises(DeploymentError, match="invalid_config"):
        check_state(Path("relative"))
    state = tmp_path / "state"
    migrate_state(state)
    alias = tmp_path / "alias"
    alias.symlink_to(state, target_is_directory=True)
    with pytest.raises(DeploymentError, match="invalid_config"):
        check_state(alias)
    with pytest.raises(DeploymentError, match="invalid_config"):
        backup_state(state, Path("relative"))
