"""Verify real PostgreSQL migrations using only owned disposable containers."""

from collections.abc import Iterator
from pathlib import Path
import json
import subprocess
import time
from uuid import UUID, uuid4

import pytest
from sqlalchemy import text

from app.contracts.runtime import RunStatus, StepSpec
from app.persistence.repository import RunRepository

pytestmark = [pytest.mark.postgresql, pytest.mark.integration]
IMAGE = (
    "postgres@sha256:f9cf3e1f0066f0eb0c48707d864f0ac5941e9ff454a072077d97a4d278d07d73"
)


def docker(*arguments: str) -> str:
    """Run an explicit Docker command, never shell syntax or broad cleanup."""
    return subprocess.run(
        ["docker", *arguments], check=True, capture_output=True, text=True
    ).stdout.strip()


@pytest.fixture
def postgres_repository() -> Iterator[RunRepository]:
    """Start one labelled database on an ephemeral localhost port, then remove it."""
    name = "agent-runtime-pg-" + uuid4().hex[:12]
    password = uuid4().hex
    started = False
    repository: RunRepository | None = None
    try:
        docker(
            "run",
            "--detach",
            "--rm",
            "--name",
            name,
            "--label",
            "agentic-template.owner=r2-persistence-test",
            "--publish",
            "127.0.0.1::5432",
            "--env",
            "POSTGRES_USER=runtime_test",
            "--env",
            "POSTGRES_DB=runtime_test",
            "--env",
            "POSTGRES_PASSWORD=" + password,
            IMAGE,
        )
        started = True
        port = json.loads(
            docker("inspect", "--format", "{{json .NetworkSettings.Ports}}", name)
        )["5432/tcp"][0]["HostPort"]
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            result = subprocess.run(
                [
                    "docker",
                    "exec",
                    name,
                    "pg_isready",
                    "-h",
                    "127.0.0.1",
                    "-U",
                    "runtime_test",
                    "-d",
                    "runtime_test",
                ],
                capture_output=True,
            )
            if result.returncode == 0:
                break
            time.sleep(0.1)
        else:
            raise RuntimeError("owned PostgreSQL test container did not become ready")
        repository = RunRepository(
            "postgresql+psycopg://runtime_test:"
            + password
            + "@127.0.0.1:"
            + port
            + "/runtime_test"
        )
        yield repository
    finally:
        if repository is not None:
            repository.close()
        if started:
            docker("rm", "--force", name)


def test_postgres_fresh_migration_checkpoint_recovery(
    postgres_repository: RunRepository,
) -> None:
    """The supported non-SQLite backend preserves checkpoint and idempotency semantics."""
    repo = postgres_repository
    repo.migrate()
    assert repo.is_ready()
    run = repo.create(
        workflow_id="sample",
        workflow_version="1.0.0",
        request={},
        configuration={},
        idempotency_key="same",
    )
    assert (
        repo.create(
            workflow_id="sample",
            workflow_version="1.0.0",
            request={},
            configuration={},
            idempotency_key="same",
        ).id
        == run.id
    )
    step = StepSpec(id="read", capability_id="web.fetch")
    repo.bind_steps(run.id, [step])
    repo.start(run.id)
    repo.start_step(run.id, step)
    repo.checkpoint(run.id, "read", {"result": "done"})
    repo.recover(run.id)
    repo.start(run.id)
    assert repo.start_step(run.id, step).attempts == 1
    assert (
        repo.finish(run.id, {"read": {"result": "done"}}).status == RunStatus.SUCCEEDED
    )


def test_postgres_populated_prior_revision_upgrade(
    postgres_repository: RunRepository,
) -> None:
    """An actual PostgreSQL N-1 upgrade preserves the existing operational row."""
    repo = postgres_repository
    repo.migrate("0001_initial")
    identifier = str(uuid4())
    with repo.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO runs (id,trace_id,owner,workflow_id,workflow_version,status,request,configuration,created_at,updated_at) VALUES (:id,:trace,:owner,:workflow,:version,:status,:request,:configuration,NOW(),NOW())"
            ),
            {
                "id": identifier,
                "trace": str(uuid4()),
                "owner": "local",
                "workflow": "sample",
                "version": "1.0.0",
                "status": "queued",
                "request": "{}",
                "configuration": "{}",
            },
        )
    repo.migrate()
    restored = repo.get(UUID(identifier))
    assert restored.workflow_id == "sample"
    assert restored.artifacts == []
    assert restored.created_at.tzinfo is not None


def test_postgres_schedule_tick_persists_and_compares_long_identity(
    postgres_repository: RunRepository, tmp_path: Path
) -> None:
    """Real PostgreSQL supports schedule namespaces, replay and source baselines."""
    import asyncio
    from datetime import UTC, datetime, timedelta

    from pydantic import HttpUrl

    from app.contracts.research import ResearchRequest
    from app.contracts.schedules import ScheduleSpec
    from app.workflows.research import create_research_service
    from app.workflows.schedules import tick

    repo = postgres_repository
    repo.migrate()
    service = create_research_service(tmp_path / "state", fixture=True)
    service.repository.close()
    service.repository = repo
    spec = ScheduleSpec(
        id="a" * 96,
        version="1" * 60 + ".0.0",
        enabled=True,
        request=ResearchRequest(
            seed_urls=[HttpUrl("https://fixture.example/")],
            objective="Find refund period",
            use_sitemap=False,
        ),
    )
    now = datetime(2026, 11, 29, 12, 1, tzinfo=UTC)
    first = asyncio.run(tick(spec, service, clock=lambda: now))
    assert asyncio.run(tick(spec, service, clock=lambda: now)) == first
    second = asyncio.run(tick(spec, service, clock=lambda: now + timedelta(hours=1)))
    assert second.previous_tick_id == first.tick_run_id
    assert (
        second.changes.added == second.changes.removed == second.changes.changed == []
    )
    assert repo.get(first.tick_run_id).artifacts
