"""Execute one explicitly requested research interval; never start a daemon."""

import asyncio
from collections.abc import Callable
from datetime import UTC, datetime
import hashlib
import json

from pydantic import JsonValue, ValidationError

from app.contracts.research import SnapshotComparison
from app.contracts.runtime import ErrorCode, RunStatus
from app.contracts.schedules import ScheduleResult, ScheduleSpec
from app.memory.store import utc_now
from app.runtime.errors import RuntimeFailure
from app.workflows.research import ResearchService

VERSION = "1.0.0"


async def tick(
    spec: ScheduleSpec,
    service: ResearchService,
    *,
    clock: Callable[[], datetime] = utc_now,
) -> ScheduleResult:
    """Run or replay one UTC interval bucket through the same research service.

    Disabled schedules and naive clocks fail before persistence. Identical
    completed buckets replay; active, failed or cancelled buckets are never
    recovered implicitly. A changed configuration requires a new spec version.
    Research artifacts and the result live in the caller's external storage.
    This is single-operator coordination, not distributed exactly-once effects.
    """
    now = clock()
    if not spec.enabled or now.tzinfo is None or now.utcoffset() is None:
        raise RuntimeFailure(ErrorCode.INVALID_CONFIG)
    now = now.astimezone(UTC)
    bucket = int(now.timestamp()) // spec.interval_seconds
    bucket_start = datetime.fromtimestamp(bucket * spec.interval_seconds, UTC)
    configuration: dict[str, JsonValue] = {
        "schedule": spec.model_dump(mode="json"),
        "research": service.configuration_snapshot(spec.request),
    }
    digest = hashlib.sha256(
        json.dumps(configuration, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    repository = service.repository
    namespace = hashlib.sha256((spec.id + ":" + spec.version).encode()).hexdigest()
    owner = "schedule:" + namespace
    filters = {
        "owner": owner,
        "workflow_id": "schedule.tick",
        "workflow_version": VERSION,
    }
    latest = repository.latest(
        owner=owner, workflow_id="schedule.tick", workflow_version=VERSION
    )
    if latest is not None and latest.configuration != configuration:
        raise RuntimeFailure(ErrorCode.SCHEMA_DRIFT)
    snapshot = repository.create(
        **filters,
        request={"bucket": bucket},
        configuration=configuration,
        idempotency_key=spec.version + ":" + str(bucket),
    )
    if snapshot.status == RunStatus.SUCCEEDED:
        try:
            return ScheduleResult.model_validate(snapshot.output)
        except ValidationError:
            raise RuntimeFailure(ErrorCode.SCHEMA_DRIFT) from None
    if snapshot.status != RunStatus.QUEUED:
        raise RuntimeFailure(ErrorCode.INVALID_STATE)
    previous = repository.latest_successful(**filters)
    baseline: ScheduleResult | None = None
    if previous is not None:
        try:
            baseline = ScheduleResult.model_validate(previous.output)
        except ValidationError:
            raise RuntimeFailure(ErrorCode.SCHEMA_DRIFT) from None
        if baseline.bucket_start >= bucket_start:
            raise RuntimeFailure(ErrorCode.INVALID_STATE)
    repository.start(snapshot.id)
    try:
        report = await service.run(
            spec.request, idempotency_key="schedule:" + str(snapshot.id)
        )
        before = (
            {source.id: source.content_hash for source in baseline.report.sources}
            if baseline is not None
            else {}
        )
        after = {source.id: source.content_hash for source in report.sources}
        result = ScheduleResult(
            tick_run_id=snapshot.id,
            schedule_id=spec.id,
            schedule_version=spec.version,
            bucket_start=bucket_start,
            config_digest=digest,
            previous_tick_id=baseline.tick_run_id if baseline else None,
            changes=SnapshotComparison(
                added=sorted(after.keys() - before.keys()),
                removed=sorted(before.keys() - after.keys()),
                changed=sorted(
                    key
                    for key in before.keys() & after.keys()
                    if before[key] != after[key]
                ),
            ),
            report=report,
        )
        artifacts = [
            source.artifact for source in report.sources if source.artifact is not None
        ]
        if report.artifact is not None:
            artifacts.append(report.artifact)
        repository.finish(
            snapshot.id, result.model_dump(mode="json"), artifacts=artifacts
        )
        return result
    except asyncio.CancelledError:
        repository.cancel(snapshot.id)
        raise
    except Exception as error:
        code = (
            error.code if isinstance(error, RuntimeFailure) else ErrorCode.STEP_FAILED
        )
        repository.fail(snapshot.id, code)
        raise RuntimeFailure(code) from None
