"""Exercise real SQLite migrations, idempotency, checkpoint recovery and safety."""

from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import text

from app.contracts.runtime import (
    ErrorCode,
    RunSnapshot,
    RunStatus,
    StepSpec,
    StepStatus,
)
from app.persistence.repository import RunRepository
from app.runtime.errors import RuntimeFailure


def repository(tmp_path: Path) -> RunRepository:
    """Select disposable external state and explicitly run actual migrations."""
    result = RunRepository(f"sqlite+pysqlite:///{tmp_path}/state.sqlite3")
    result.migrate()
    return result


def create(repo: RunRepository, *, idempotency_key: str | None = None) -> RunSnapshot:
    """Create one local synthetic workflow run."""
    return repo.create(
        workflow_id="website.research",
        workflow_version="1.0.0",
        request={"goal": "sample"},
        configuration={"profile": "fixture"},
        idempotency_key=idempotency_key,
    )


def test_migrations_and_operational_state_are_separate_from_legacy_history(
    tmp_path: Path,
) -> None:
    """A fresh database supports state transitions without writing history files."""
    repo = repository(tmp_path)
    run = create(repo)
    assert run.status == RunStatus.QUEUED
    assert repo.current_revision() == "0002_artifacts"
    assert repo.is_ready()
    assert repo.list()[0].id == run.id
    assert repo.start(run.id).status == RunStatus.RUNNING
    assert repo.finish(run.id, {"report": "done"}).status == RunStatus.SUCCEEDED
    assert repo.get(run.id).output == {"report": "done"}
    assert not (tmp_path / "runs").exists()
    repo.close()


def test_idempotency_returns_same_run_but_rejects_conflicting_request(
    tmp_path: Path,
) -> None:
    """A retry cannot create a second logical run or change the original input."""
    repo = repository(tmp_path)
    first = create(repo, idempotency_key="same")
    second = create(repo, idempotency_key="same")
    assert first.id == second.id
    with pytest.raises(RuntimeFailure) as failure:
        repo.create(
            workflow_id="website.research",
            workflow_version="1.0.0",
            request={"goal": "different"},
            configuration={"profile": "fixture"},
            idempotency_key="same",
        )
    assert failure.value.code == ErrorCode.IDEMPOTENCY_CONFLICT
    assert len(repo.list()) == 1


def test_recovery_keeps_completed_checkpoints_and_requeues_interrupted_step(
    tmp_path: Path,
) -> None:
    """A crashed process can resume without repeating completed step effects."""
    repo = repository(tmp_path)
    run = create(repo)
    first = StepSpec(id="fetch", capability_id="web.fetch")
    second = StepSpec(
        id="report", capability_id="research.report", depends_on=("fetch",)
    )
    repo.bind_steps(run.id, [first, second])
    repo.start(run.id)
    repo.start_step(run.id, first)
    repo.checkpoint(run.id, "fetch", {"pages": 1})
    repo.start_step(run.id, second)
    reopened = RunRepository(f"sqlite+pysqlite:///{tmp_path}/state.sqlite3")
    recovered = reopened.recover(run.id)
    assert recovered.status == RunStatus.QUEUED
    assert recovered.steps[0].status == StepStatus.SUCCEEDED
    assert recovered.steps[0].output == {"pages": 1}
    assert recovered.steps[1].status == StepStatus.QUEUED
    assert recovered.steps[1].attempts == 1
    reopened.start(run.id)
    reopened.start_step(run.id, second)
    assert reopened.checkpoint(run.id, "report", {"result": "done"}).attempts == 2


def test_checkpoints_are_idempotent_and_graph_versions_cannot_drift(
    tmp_path: Path,
) -> None:
    """Immutable step metadata/output prevents silently changing a recovered run."""
    repo = repository(tmp_path)
    run = create(repo)
    step = StepSpec(id="fetch", capability_id="web.fetch")
    repo.bind_steps(run.id, [step])
    repo.start(run.id)
    repo.start_step(run.id, step)
    assert repo.checkpoint(run.id, "fetch", {"ok": True}) == repo.checkpoint(
        run.id, "fetch", {"ok": True}
    )
    with pytest.raises(RuntimeFailure):
        repo.checkpoint(run.id, "fetch", {"ok": False})
    with pytest.raises(RuntimeFailure):
        repo.bind_steps(
            run.id, [step.model_copy(update={"capability_version": "2.0.0"})]
        )


def test_invalid_transitions_missing_runs_and_safe_errors(tmp_path: Path) -> None:
    """Unknown or terminal state is rejected using stable public error categories."""
    repo = repository(tmp_path)
    with pytest.raises(RuntimeFailure) as missing:
        repo.get(uuid4())
    assert missing.value.code == ErrorCode.NOT_FOUND
    run = create(repo)
    with pytest.raises(RuntimeFailure):
        repo.finish(run.id, {})
    repo.start(run.id)
    with pytest.raises(RuntimeFailure):
        repo.start(run.id)
    repo.fail(run.id, ErrorCode.STEP_FAILED)
    assert repo.get(run.id).error_code == ErrorCode.STEP_FAILED
    assert repo.recover(run.id).status == RunStatus.QUEUED
    assert repo.cancel(run.id).status == RunStatus.CANCELLED
    assert repo.recover(run.id).status == RunStatus.QUEUED


def test_config_and_input_secrets_are_not_persisted(tmp_path: Path) -> None:
    """Known credential fields cannot appear in operational snapshots."""
    repo = repository(tmp_path)
    run = repo.create(
        workflow_id="sample",
        workflow_version="1.0.0",
        request={"api_key": "not-a-real-key"},
        configuration={
            "authorization": "private-value",
            "nested": {"password": "sensitive"},
        },
    )
    assert "not-a-real-key" not in repo.get(run.id).model_dump_json()
    assert "private-value" not in repo.get(run.id).model_dump_json()
    assert "sensitive" not in repo.get(run.id).model_dump_json()


def test_prior_revision_upgrade_preserves_existing_run(tmp_path: Path) -> None:
    """Alembic applies an actual additive migration to a populated prior schema."""
    repo = RunRepository(f"sqlite+pysqlite:///{tmp_path}/prior.sqlite3")
    repo.migrate("0001_initial")
    identifier = str(uuid4())
    with repo.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO runs (id,trace_id,owner,workflow_id,workflow_version,status,request,configuration,created_at,updated_at) VALUES (:id,:trace_id,:owner,:workflow,:version,:status,:request,:config,:created,:updated)"
            ),
            {
                "id": identifier,
                "trace_id": str(uuid4()),
                "owner": "local",
                "workflow": "sample",
                "version": "1.0.0",
                "status": "queued",
                "request": "{}",
                "config": "{}",
                "created": "2026-11-29 00:00:00",
                "updated": "2026-11-29 00:00:00",
            },
        )
    repo.migrate()
    from uuid import UUID

    restored = repo.get(UUID(identifier))
    assert restored.workflow_id == "sample"
    assert restored.artifacts == []


def test_unmigrated_or_divergent_database_is_not_ready(tmp_path: Path) -> None:
    """Missing schema or an unknown revision cannot falsely pass readiness."""
    repo = RunRepository(f"sqlite+pysqlite:///{tmp_path}/missing.sqlite3")
    assert not repo.is_ready()
    with pytest.raises(RuntimeFailure):
        create(repo)
    repo.migrate()
    with repo.engine.begin() as connection:
        connection.execute(
            text("UPDATE alembic_version SET version_num='unknown_revision'")
        )
    assert not repo.is_ready()
    with pytest.raises(RuntimeFailure):
        repo.migrate()


def test_success_cannot_be_claimed_with_unfinished_steps(tmp_path: Path) -> None:
    """Partial operational work cannot become a successful run."""
    repo = repository(tmp_path)
    run = create(repo)
    repo.bind_steps(run.id, [StepSpec(id="step", capability_id="sample.step")])
    repo.start(run.id)
    with pytest.raises(RuntimeFailure) as error:
        repo.finish(run.id, {"report": "claimed done"})
    assert error.value.code == ErrorCode.INVALID_STATE


def test_corrupted_state_does_not_leak_its_contents(tmp_path: Path) -> None:
    """Malformed stored metadata produces a sanitized storage failure."""
    repo = repository(tmp_path)
    run = create(repo)
    with repo.engine.begin() as connection:
        connection.execute(
            text("UPDATE runs SET status=:status WHERE id=:id"),
            {"status": "sensitive-invalid-status", "id": str(run.id)},
        )
    with pytest.raises(RuntimeFailure) as error:
        repo.get(run.id)
    assert error.value.code == ErrorCode.STORAGE_UNAVAILABLE
    assert "sensitive" not in str(error.value)


def test_multiple_migration_heads_are_not_reported_ready(tmp_path: Path) -> None:
    """Divergent revision metadata blocks readiness and migration."""
    repo = repository(tmp_path)
    with repo.engine.begin() as connection:
        connection.execute(
            text("INSERT INTO alembic_version(version_num) VALUES ('0001_initial')")
        )
    assert not repo.is_ready()
    with pytest.raises(RuntimeFailure):
        repo.migrate()


def test_direct_sqlite_url_cannot_escape_into_checkout_through_symlink(
    tmp_path: Path,
) -> None:
    """Direct URLs receive the same resolved-location protection as settings."""
    checkout = tmp_path / "checkout"
    (checkout / ".git").mkdir(parents=True)
    (checkout / ".git/HEAD").write_text("ref: refs/heads/main\n")
    alias = tmp_path / "alias"
    (checkout / "data").mkdir()
    alias.symlink_to(checkout / "data", target_is_directory=True)
    with pytest.raises(RuntimeFailure) as error:
        RunRepository(f"sqlite+pysqlite:///{alias}/state.sqlite3")
    assert error.value.code == ErrorCode.INVALID_CONFIG
    assert not (checkout / "data/state.sqlite3").exists()


def test_injected_engine_requires_explicit_trust(tmp_path: Path) -> None:
    """A configured engine is an intentional caller-owned security/pool decision."""
    from sqlalchemy import create_engine

    engine = create_engine("sqlite://")
    try:
        with pytest.raises(RuntimeFailure):
            RunRepository(engine)
        trusted = RunRepository(engine, trusted_engine=True)
        trusted.migrate()
        assert create(trusted).status == RunStatus.QUEUED
        trusted.close()
    finally:
        engine.dispose()


def test_new_sqlite_namespace_and_file_are_private_without_chmod_existing_data(
    tmp_path: Path,
) -> None:
    """New state is private, while user-owned existing permissions stay untouched."""
    from stat import S_IMODE

    database = tmp_path / "new" / "project" / "state.sqlite3"
    repo = RunRepository(f"sqlite+pysqlite:///{database}")
    repo.migrate()
    assert S_IMODE(database.parent.stat().st_mode) == 0o700
    assert S_IMODE(database.stat().st_mode) == 0o600
    database.parent.chmod(0o750)
    database.chmod(0o640)
    repo.migrate()
    assert S_IMODE(database.parent.stat().st_mode) == 0o750
    assert S_IMODE(database.stat().st_mode) == 0o640


def test_missing_sqlite_readiness_does_not_create_a_database(tmp_path: Path) -> None:
    """Inspecting readiness cannot create a database ahead of secure migration."""
    database = tmp_path / "not-created.sqlite3"
    repo = RunRepository(f"sqlite+pysqlite:///{database}")
    assert repo.current_revision() is None
    assert not repo.is_ready()
    assert not database.exists()


def test_latest_queries_filter_owner_workflow_version_and_success() -> None:
    """Find a schedule baseline without scanning a bounded unrelated history list."""
    repository = RunRepository("sqlite:///:memory:")
    repository.migrate()
    filters = {
        "workflow_id": "schedule.tick",
        "workflow_version": "1.0.0",
        "owner": "schedule:a:1.0.0",
    }
    assert (
        repository.latest(
            owner="schedule:a:1.0.0",
            workflow_id="schedule.tick",
            workflow_version="1.0.0",
        )
        is None
    )

    def create(
        *,
        owner: str = "schedule:a:1.0.0",
        workflow_id: str = "schedule.tick",
        version: str = "1.0.0",
    ) -> RunSnapshot:
        return repository.create(
            owner=owner,
            workflow_id=workflow_id,
            workflow_version=version,
            request={},
            configuration={},
        )

    successful = create()
    repository.start(successful.id)
    repository.finish(successful.id, {"saved": True})
    pending = create()
    create(owner="schedule:b:1.0.0")
    create(workflow_id="website.research")
    create(version="2.0.0")
    latest = repository.latest(
        owner="schedule:a:1.0.0", workflow_id="schedule.tick", workflow_version="1.0.0"
    )
    assert latest is not None and latest.id == pending.id
    baseline = repository.latest_successful(**filters)
    assert baseline is not None and baseline.id == successful.id
    repository.close()
