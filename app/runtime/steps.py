"""Bounded execution of trusted, explicitly bound application steps, not a DSL."""

import asyncio
from collections.abc import Awaitable, Callable, Mapping, Sequence
from copy import deepcopy
from dataclasses import dataclass
from types import MappingProxyType
from uuid import UUID

from pydantic import JsonValue
from pydantic_ai.exceptions import UsageLimitExceeded

from app.contracts.runtime import (
    ErrorCode,
    ExecutionLimits,
    RunStatus,
    StepSpec,
    StepStatus,
)
from app.persistence.repository import RunRepository
from app.runtime.errors import RuntimeFailure

StepFunction = Callable[[Mapping[str, JsonValue]], Awaitable[JsonValue]]
StepPredicate = Callable[[Mapping[str, JsonValue]], bool]


@dataclass(frozen=True)
class StepTask:
    """A declared capability plus a trusted callable and optional Python route.

    Neither callable nor predicate can come from an import path or expression
    in untrusted configuration. The application supplies both explicitly.
    """

    spec: StepSpec
    call: StepFunction
    when: StepPredicate | None = None


def validate_steps(specs: Sequence[StepSpec], *, limits: ExecutionLimits) -> None:
    """Reject missing/cyclic dependencies, invalid bindings and step budgets."""
    if not specs or len(specs) > limits.max_steps:
        raise RuntimeFailure(ErrorCode.BUDGET_EXCEEDED)
    by_id = {spec.id: spec for spec in specs}
    if len(by_id) != len(specs):
        raise RuntimeFailure(ErrorCode.INVALID_GRAPH)
    for spec in specs:
        if not set(spec.depends_on).issubset(by_id) or any(
            binding.step_id not in spec.depends_on for binding in spec.bindings.values()
        ):
            raise RuntimeFailure(ErrorCode.INVALID_GRAPH)
    pending = set(by_id)
    resolved: set[str] = set()
    while pending:
        ready = {
            identifier
            for identifier in pending
            if set(by_id[identifier].depends_on).issubset(resolved)
        }
        if not ready:
            raise RuntimeFailure(ErrorCode.INVALID_GRAPH)
        pending -= ready
        resolved |= ready


def bound_inputs(
    spec: StepSpec, outputs: Mapping[str, JsonValue]
) -> Mapping[str, JsonValue]:
    """Read explicit dict/list paths only, copying data across step boundaries."""
    result: dict[str, JsonValue] = {}
    try:
        for alias, binding in spec.bindings.items():
            value = outputs[binding.step_id]
            for segment in binding.output_path:
                if isinstance(segment, str) and isinstance(value, dict):
                    value = value[segment]
                elif (
                    isinstance(segment, int)
                    and isinstance(value, list)
                    and segment >= 0
                ):
                    value = value[segment]
                else:
                    raise RuntimeFailure(ErrorCode.INVALID_GRAPH)
            result[alias] = deepcopy(value)
    except KeyError, IndexError:
        raise RuntimeFailure(ErrorCode.INVALID_GRAPH) from None
    return MappingProxyType(result)


def _category(error: BaseException) -> ErrorCode:
    if isinstance(error, BaseExceptionGroup):
        codes = [_category(item) for item in error.exceptions]
        return next(
            (code for code in codes if code != ErrorCode.CANCELLED), ErrorCode.CANCELLED
        )
    if isinstance(error, RuntimeFailure):
        return error.code
    if isinstance(error, UsageLimitExceeded):
        return ErrorCode.BUDGET_EXCEEDED
    if isinstance(error, TimeoutError):
        return ErrorCode.TIMEOUT
    if isinstance(error, asyncio.CancelledError):
        return ErrorCode.CANCELLED
    return ErrorCode.STEP_FAILED


async def _execute_one(
    task: StepTask,
    *,
    run_id: UUID,
    repository: RunRepository,
    outputs: dict[str, JsonValue],
    semaphore: asyncio.Semaphore,
) -> None:
    async with semaphore:
        for attempt in range(task.spec.max_attempts):
            repository.start_step(run_id, task.spec)
            try:
                inputs = bound_inputs(task.spec, outputs)
                if task.when is not None and not task.when(inputs):
                    repository.checkpoint(
                        run_id, task.spec.id, None, status=StepStatus.SKIPPED
                    )
                    outputs[task.spec.id] = None
                    return
                async with asyncio.timeout(task.spec.timeout_seconds):
                    result = await task.call(inputs)
                checkpoint = repository.checkpoint(run_id, task.spec.id, result)
                outputs[task.spec.id] = checkpoint.output
                return
            except asyncio.CancelledError:
                repository.checkpoint(
                    run_id,
                    task.spec.id,
                    None,
                    status=StepStatus.CANCELLED,
                    error_code=ErrorCode.CANCELLED,
                )
                raise
            except Exception as error:
                code = _category(error)
                repository.checkpoint(
                    run_id,
                    task.spec.id,
                    None,
                    status=StepStatus.FAILED,
                    error_code=code,
                )
                if attempt + 1 == task.spec.max_attempts:
                    raise RuntimeFailure(code) from None


async def execute_steps(
    tasks: Sequence[StepTask],
    *,
    run_id: UUID,
    repository: RunRepository,
    limits: ExecutionLimits,
    finalize_run: bool = True,
) -> dict[str, JsonValue]:
    """Run a fixed DAG with bounded concurrency, deadlines and persisted results.

    A successful run stores/returns the mapping of step IDs to JSON outputs.
    With finalize_run=False, complete checkpoints leave the run running so the
    application can finish with explicit typed artifact refs in one transaction.
    An explicit recover call requeues interrupted state; completed checkpoints
    are reused. Effects preceding an uncommitted checkpoint are not exactly-once.
    No callable is loaded from a config expression, and no model is selected.
    """
    specs = [task.spec for task in tasks]
    validate_steps(specs, limits=limits)
    repository.bind_steps(run_id, specs)
    run = repository.get(run_id)
    outputs = {
        step.spec.id: step.output
        for step in run.steps
        if step.status in {StepStatus.SUCCEEDED, StepStatus.SKIPPED}
    }
    if run.status == RunStatus.SUCCEEDED:
        return outputs
    repository.start(run_id)
    pending = {task.spec.id: task for task in tasks if task.spec.id not in outputs}
    semaphore = asyncio.Semaphore(limits.max_concurrency)
    try:
        async with asyncio.timeout(limits.timeout_seconds):
            while pending:
                ready = [
                    task
                    for _, task in sorted(pending.items())
                    if set(task.spec.depends_on).issubset(outputs)
                ]
                if not ready:
                    raise RuntimeFailure(ErrorCode.INVALID_GRAPH)
                async with asyncio.TaskGroup() as group:
                    active = [
                        group.create_task(
                            _execute_one(
                                task,
                                run_id=run_id,
                                repository=repository,
                                outputs=outputs,
                                semaphore=semaphore,
                            )
                        )
                        for task in ready
                    ]
                if any(task.cancelled() for task in active):
                    raise asyncio.CancelledError
                for task in ready:
                    del pending[task.spec.id]
        if finalize_run:
            repository.finish(run_id, outputs)
        return outputs
    except asyncio.CancelledError:
        repository.cancel(run_id)
        raise
    except Exception as error:
        code = _category(error)
        repository.fail(run_id, code)
        raise RuntimeFailure(code) from None
