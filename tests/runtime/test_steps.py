"""Execute a small injected DAG with budgets and persisted recovery checkpoints."""

import asyncio
from collections.abc import Mapping
from pathlib import Path

import pytest
from pydantic import JsonValue, ValidationError

from app.contracts.runtime import (
    DependencyBinding,
    ErrorCode,
    ExecutionLimits,
    RunStatus,
    StepSpec,
    StepStatus,
)
from app.persistence.repository import RunRepository
from app.runtime.errors import RuntimeFailure
from app.runtime.steps import StepTask, execute_steps


def repository(tmp_path: Path) -> RunRepository:
    """Migrate one isolated database used by a synthetic fixed workflow."""
    result = RunRepository(f"sqlite+pysqlite:///{tmp_path}/steps.sqlite3")
    result.migrate()
    return result


def test_bindings_and_idempotent_successful_replay(tmp_path: Path) -> None:
    """Inputs come from named dependencies, and completed effects are not repeated."""
    repo = repository(tmp_path)
    run = repo.create(
        workflow_id="sample", workflow_version="1.0.0", request={}, configuration={}
    )
    seen: list[str] = []

    async def fetch(inputs: Mapping[str, JsonValue]) -> JsonValue:
        seen.append("fetch")
        return {"nested": {"text": "example"}}

    async def report(inputs: Mapping[str, JsonValue]) -> JsonValue:
        seen.append("report")
        return {"report": inputs["source"]}

    tasks = [
        StepTask(StepSpec(id="fetch", capability_id="web.fetch"), fetch),
        StepTask(
            StepSpec(
                id="report",
                capability_id="research.report",
                depends_on=("fetch",),
                bindings={
                    "source": DependencyBinding(
                        step_id="fetch", output_path=("nested", "text")
                    )
                },
            ),
            report,
        ),
    ]
    result = asyncio.run(
        execute_steps(tasks, run_id=run.id, repository=repo, limits=ExecutionLimits())
    )
    assert result["report"] == {"report": "example"}
    assert repo.get(run.id).status == RunStatus.SUCCEEDED
    assert (
        asyncio.run(
            execute_steps(
                tasks, run_id=run.id, repository=repo, limits=ExecutionLimits()
            )
        )
        == result
    )
    assert seen == ["fetch", "report"]


def test_max_concurrency_is_bounded(tmp_path: Path) -> None:
    """Independent ready steps run concurrently without exceeding their budget."""
    repo = repository(tmp_path)
    run = repo.create(
        workflow_id="sample", workflow_version="1.0.0", request={}, configuration={}
    )
    active = 0
    peak = 0

    async def work(inputs: Mapping[str, JsonValue]) -> JsonValue:
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.01)
        active -= 1
        return True

    tasks = [
        StepTask(StepSpec(id=f"work{i}", capability_id="sample.work"), work)
        for i in range(4)
    ]
    asyncio.run(
        execute_steps(
            tasks,
            run_id=run.id,
            repository=repo,
            limits=ExecutionLimits(max_concurrency=2),
        )
    )
    assert peak == 2


def test_failure_is_categorized_and_recovery_reuses_successful_step(
    tmp_path: Path,
) -> None:
    """After repair, resume does not repeat an earlier completed effect."""
    repo = repository(tmp_path)
    run = repo.create(
        workflow_id="sample", workflow_version="1.0.0", request={}, configuration={}
    )
    seen: list[str] = []
    fail = True

    async def first(inputs: Mapping[str, JsonValue]) -> JsonValue:
        seen.append("first")
        return {"ok": True}

    async def second(inputs: Mapping[str, JsonValue]) -> JsonValue:
        if fail:
            raise ValueError("sensitive-provider-contents")
        return "done"

    tasks = [
        StepTask(StepSpec(id="first", capability_id="sample.first"), first),
        StepTask(
            StepSpec(id="second", capability_id="sample.second", depends_on=("first",)),
            second,
        ),
    ]
    with pytest.raises(RuntimeFailure) as error:
        asyncio.run(
            execute_steps(
                tasks, run_id=run.id, repository=repo, limits=ExecutionLimits()
            )
        )
    assert error.value.code == ErrorCode.STEP_FAILED
    assert "sensitive" not in repo.get(run.id).model_dump_json()
    assert repo.get(run.id).status == RunStatus.FAILED
    fail = False
    repo.recover(run.id)
    assert (
        asyncio.run(
            execute_steps(
                tasks, run_id=run.id, repository=repo, limits=ExecutionLimits()
            )
        )["second"]
        == "done"
    )
    assert seen == ["first"]


def test_deadline_cancels_work_and_records_safe_timeout(tmp_path: Path) -> None:
    """An unresponsive injected capability cannot keep the workflow alive."""
    repo = repository(tmp_path)
    run = repo.create(
        workflow_id="sample", workflow_version="1.0.0", request={}, configuration={}
    )

    async def slow(inputs: Mapping[str, JsonValue]) -> JsonValue:
        await asyncio.sleep(5)
        return None

    with pytest.raises(RuntimeFailure) as error:
        asyncio.run(
            execute_steps(
                [StepTask(StepSpec(id="slow", capability_id="sample.slow"), slow)],
                run_id=run.id,
                repository=repo,
                limits=ExecutionLimits(timeout_seconds=0.01),
            )
        )
    assert error.value.code == ErrorCode.TIMEOUT
    assert repo.get(run.id).error_code == ErrorCode.TIMEOUT
    assert repo.get(run.id).steps[0].status == StepStatus.CANCELLED


def test_explicit_cancellation_is_persisted_and_propagated(tmp_path: Path) -> None:
    """Caller cancellation is not mislabeled as a successful result."""
    repo = repository(tmp_path)
    run = repo.create(
        workflow_id="sample", workflow_version="1.0.0", request={}, configuration={}
    )

    async def cancelled(inputs: Mapping[str, JsonValue]) -> JsonValue:
        raise asyncio.CancelledError

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(
            execute_steps(
                [
                    StepTask(
                        StepSpec(id="cancel", capability_id="sample.cancel"), cancelled
                    )
                ],
                run_id=run.id,
                repository=repo,
                limits=ExecutionLimits(),
            )
        )
    assert repo.get(run.id).status == RunStatus.CANCELLED


def test_only_explicit_read_retries_and_routes_execute(tmp_path: Path) -> None:
    """A fixed predicate may skip work; eligible retries remain bounded."""
    repo = repository(tmp_path)
    run = repo.create(
        workflow_id="sample", workflow_version="1.0.0", request={}, configuration={}
    )
    attempts = 0

    async def flaky(inputs: Mapping[str, JsonValue]) -> JsonValue:
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise OSError("temporary failure")
        return "done"

    async def forbidden(inputs: Mapping[str, JsonValue]) -> JsonValue:
        raise AssertionError("route should skip")

    tasks = [
        StepTask(
            StepSpec(
                id="read",
                capability_id="sample.read",
                side_effect="read",
                retryable=True,
                max_attempts=2,
            ),
            flaky,
        ),
        StepTask(
            StepSpec(id="skip", capability_id="sample.skip", depends_on=("read",)),
            forbidden,
            when=lambda _: False,
        ),
    ]
    result = asyncio.run(
        execute_steps(tasks, run_id=run.id, repository=repo, limits=ExecutionLimits())
    )
    assert result["read"] == "done"
    assert result["skip"] is None
    assert repo.get(run.id).steps[0].attempts == 2
    assert repo.get(run.id).steps[1].status == StepStatus.SKIPPED
    with pytest.raises(ValidationError):
        StepSpec(
            id="write",
            capability_id="sample.write",
            side_effect="write",
            retryable=True,
            max_attempts=2,
        )


@pytest.mark.parametrize("kind", ["cycle", "missing", "duplicate", "binding", "budget"])
def test_invalid_graph_is_rejected_before_execution(tmp_path: Path, kind: str) -> None:
    """Malformed metadata cannot trigger a callable or transition a run."""
    repo = repository(tmp_path)
    run = repo.create(
        workflow_id="sample", workflow_version="1.0.0", request={}, configuration={}
    )

    async def forbidden(inputs: Mapping[str, JsonValue]) -> JsonValue:
        raise AssertionError("invalid graph executed")

    first = StepSpec(id="one", capability_id="sample.one")
    second = StepSpec(id="two", capability_id="sample.two")
    if kind == "cycle":
        first = first.model_copy(update={"depends_on": ("two",)})
        second = second.model_copy(update={"depends_on": ("one",)})
    elif kind == "missing":
        second = second.model_copy(update={"depends_on": ("absent",)})
    elif kind == "duplicate":
        second = first
    elif kind == "binding":
        second = second.model_copy(
            update={"bindings": {"source": DependencyBinding(step_id="one")}}
        )
    with pytest.raises(RuntimeFailure):
        asyncio.run(
            execute_steps(
                [StepTask(first, forbidden), StepTask(second, forbidden)],
                run_id=run.id,
                repository=repo,
                limits=ExecutionLimits(max_steps=1 if kind == "budget" else 16),
            )
        )
    assert repo.get(run.id).status == RunStatus.QUEUED


def test_sdk_usage_limit_is_categorized_as_budget_failure(tmp_path: Path) -> None:
    """Upstream agent budget exceptions remain a public budget category."""
    from pydantic_ai.exceptions import UsageLimitExceeded

    repo = repository(tmp_path)
    run = repo.create(
        workflow_id="sample", workflow_version="1.0.0", request={}, configuration={}
    )

    async def exhausted(inputs: Mapping[str, JsonValue]) -> JsonValue:
        raise UsageLimitExceeded("private usage details")

    with pytest.raises(RuntimeFailure) as error:
        asyncio.run(
            execute_steps(
                [
                    StepTask(
                        StepSpec(id="agent", capability_id="sample.agent"), exhausted
                    )
                ],
                run_id=run.id,
                repository=repo,
                limits=ExecutionLimits(),
            )
        )
    assert error.value.code == ErrorCode.BUDGET_EXCEEDED
    assert "private usage" not in repo.get(run.id).model_dump_json()


def test_domain_can_own_finalization_and_explicit_artifact_references(
    tmp_path: Path,
) -> None:
    """The domain commits known refs after complete checkpoints, without JSON scanning."""
    from uuid import uuid4
    from app.contracts.artifacts import ArtifactRef

    repo = repository(tmp_path)
    run = repo.create(
        workflow_id="sample", workflow_version="1.0.0", request={}, configuration={}
    )

    async def report(inputs: Mapping[str, JsonValue]) -> JsonValue:
        return {"report": "complete"}

    outputs = asyncio.run(
        execute_steps(
            [StepTask(StepSpec(id="report", capability_id="sample.report"), report)],
            run_id=run.id,
            repository=repo,
            limits=ExecutionLimits(),
            finalize_run=False,
        )
    )
    assert repo.get(run.id).status == RunStatus.RUNNING
    assert repo.get(run.id).steps[0].status == StepStatus.SUCCEEDED
    reference = ArtifactRef(
        id=uuid4(),
        uri="file:///synthetic/report",
        media_type="text/plain",
        size_bytes=8,
    )
    finished = repo.finish(run.id, outputs, artifacts=[reference])
    assert finished.status == RunStatus.SUCCEEDED
    assert finished.artifacts == [reference]
