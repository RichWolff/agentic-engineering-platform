"""Verify external run-history isolation and retention without model execution."""

from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.config.history import HistorySettings
from app.contracts.history import RunRecord
from app.memory.store import HistoryStore

NOW = datetime(2026, 11, 29, tzinfo=UTC)


def store(tmp_path: Path, project: str = "one") -> HistoryStore:
    """Select explicit storage separate from a synthetic checkout."""
    repository = tmp_path / "checkout"
    repository.mkdir(exist_ok=True)
    return HistoryStore(
        HistorySettings(enabled=True, root=tmp_path / "external", project=project),
        repository_root=repository,
        clock=lambda: NOW,
    )


def test_disabled_history_performs_no_io(tmp_path: Path) -> None:
    """A user who has not enabled history gets no implicit memory directory."""
    history = HistoryStore(HistorySettings(), repository_root=tmp_path)
    with history.record("example", {"goal": "sample"}) as run:
        run.output = {"result": "done"}
    assert list(tmp_path.iterdir()) == []


def test_enabled_history_requires_location_and_project() -> None:
    """User storage choices must be explicit."""
    with pytest.raises(ValidationError):
        HistorySettings(enabled=True)


def test_checkout_and_symlink_paths_are_rejected(tmp_path: Path) -> None:
    """Memory must remain external even through a symbolic link."""
    repository = tmp_path / "checkout"
    repository.mkdir()
    alias = tmp_path / "alias"
    alias.symlink_to(repository, target_is_directory=True)
    for root in [repository / "memory", alias / "memory"]:
        with pytest.raises(ValueError, match="repository"):
            HistoryStore(
                HistorySettings(enabled=True, root=root, project="one"),
                repository_root=repository,
            )


def test_success_is_recorded_and_secrets_are_redacted(tmp_path: Path) -> None:
    """Future runners can persist structured outcomes without configuration dumps."""
    history = store(tmp_path)
    with history.record("example", {"api_key": "private", "goal": "sample"}) as run:
        run.output = {"result": "done"}
    records = history.list_runs()
    assert len(records) == 1
    assert records[0].status == "succeeded"
    assert records[0].task_input["api_key"] == "[REDACTED]"
    assert "private" not in records[0].model_dump_json()
    assert store(tmp_path, "two").list_runs() == []


def test_failure_is_recorded_without_exception_contents(tmp_path: Path) -> None:
    """Errors still propagate, while history stores only their exception type."""
    history = store(tmp_path)
    with pytest.raises(RuntimeError):
        with history.record("example", {}):
            raise RuntimeError("sensitive exception contents")
    record = history.list_runs()[0]
    assert record.status == "failed"
    assert record.error_type == "RuntimeError"
    assert "sensitive" not in record.model_dump_json()


def test_retention_dry_run_and_project_isolation(tmp_path: Path) -> None:
    """Only expired records in the selected namespace can be purged."""
    history = store(tmp_path)
    recent = RunRecord(
        task_id="example",
        task_input={},
        started_at=NOW,
        finished_at=NOW,
        status="succeeded",
    )
    history.save(recent)
    old = recent.model_copy(
        update={
            "id": uuid4(),
            "started_at": NOW - timedelta(days=31),
            "finished_at": NOW - timedelta(days=31),
        }
    )
    directory = tmp_path / "external" / "one" / "runs"
    (directory / f"{old.id}.json").write_text(old.model_dump_json())
    assert history.purge() == [old.id]
    assert (directory / f"{old.id}.json").exists()
    assert history.purge(apply=True) == [old.id]
    assert not (directory / f"{old.id}.json").exists()

    assert [record.id for record in history.list_runs()] == [recent.id]


def test_retention_boundary_and_other_project_are_preserved(tmp_path: Path) -> None:
    """Pruning respects the strict cutoff and cannot delete a neighbor's runs."""
    history = store(tmp_path)
    neighbor = store(tmp_path, "neighbor")
    boundary = NOW - timedelta(days=30)
    record = RunRecord(
        task_id="example",
        task_input={},
        started_at=boundary,
        finished_at=boundary,
        status="succeeded",
    )
    history.save(record)
    neighbor.save(record)
    assert history.purge(apply=True) == []
    assert neighbor.list_runs() == [record]
    old = record.model_copy(
        update={
            "id": uuid4(),
            "started_at": boundary - timedelta(seconds=1),
            "finished_at": boundary - timedelta(seconds=1),
        }
    )
    history.save(old)
    assert [item.id for item in history.list_runs()] == [record.id]
    assert neighbor.list_runs() == [record]


def test_symlinked_project_cannot_redirect_history(tmp_path: Path) -> None:
    """Revalidate namespaces before writes when a directory changes after setup."""
    history = store(tmp_path)
    external = tmp_path / "external"
    external.mkdir()
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (external / "one").symlink_to(elsewhere, target_is_directory=True)
    with pytest.raises(ValueError, match="escapes"):
        with history.record("example", {}):
            pass
    assert list(elsewhere.iterdir()) == []


def test_atomic_failure_leaves_no_partial_record(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An interrupted final rename leaves no corrupt JSON or temporary file."""

    def fail_replace(source: object, destination: object) -> None:
        raise OSError("simulated storage failure")

    monkeypatch.setattr("app.memory.store.os.replace", fail_replace)
    history = store(tmp_path)
    with pytest.raises(OSError):
        with history.record("example", {}):
            pass
    assert list((tmp_path / "external" / "one" / "runs").iterdir()) == []


def test_history_ignores_symlinked_record(tmp_path: Path) -> None:
    """Reading and purging never follow a run file outside the namespace."""
    history = store(tmp_path)
    with history.record("example", {}):
        pass
    directory = tmp_path / "external" / "one" / "runs"
    identifier = uuid4()
    target = tmp_path / "private.json"
    target.write_text("private data")
    (directory / f"{identifier}.json").symlink_to(target)
    assert len(history.list_runs()) == 1
    history.purge(apply=True)
    assert target.read_text() == "private data"


def test_storage_failure_does_not_mask_original_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A failing task remains diagnosable even when history is unavailable."""
    history = store(tmp_path)

    def unavailable(record: RunRecord) -> None:
        raise OSError("storage unavailable")

    monkeypatch.setattr(history, "save", unavailable)
    with pytest.raises(RuntimeError, match="task failed"):
        with history.record("example", {}):
            raise RuntimeError("task failed")


def test_purge_cli_previews_then_applies_external_retention(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The operator must request apply before the CLI removes an expired run."""
    import json
    from app.memory.__main__ import main

    history = store(tmp_path)
    with history.record("example", {}):
        pass
    record = history.list_runs()[0]
    old = record.model_copy(
        update={
            "started_at": NOW - timedelta(days=3650),
            "finished_at": NOW - timedelta(days=3650),
        }
    )
    path = tmp_path / "external" / "one" / "runs" / f"{record.id}.json"
    path.write_text(old.model_dump_json())
    monkeypatch.setenv("SCAFFOLD_HISTORY_ENABLED", "true")
    monkeypatch.setenv("SCAFFOLD_HISTORY_ROOT", str(tmp_path / "external"))
    monkeypatch.setenv("SCAFFOLD_HISTORY_PROJECT", "one")
    monkeypatch.setattr("sys.argv", ["history", "purge"])
    main()
    assert json.loads(capsys.readouterr().out)["applied"] is False
    assert path.exists()
    monkeypatch.setattr("sys.argv", ["history", "purge", "--apply"])
    main()
    assert json.loads(capsys.readouterr().out)["expired_ids"] == [str(record.id)]
    assert not path.exists()


def test_project_symlink_cannot_alias_another_project(tmp_path: Path) -> None:
    """A symlink within the external root must not merge project namespaces."""
    neighbor = store(tmp_path, "neighbor")
    with neighbor.record("example", {}):
        pass
    (tmp_path / "external" / "one").symlink_to(
        tmp_path / "external" / "neighbor", target_is_directory=True
    )
    with pytest.raises(ValueError, match="namespace"):
        store(tmp_path, "one")
