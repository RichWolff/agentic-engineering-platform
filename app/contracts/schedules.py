"""Opt-in manual research schedules and persisted source-change results."""

from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, Field

from app.contracts.records import Record
from app.contracts.research import ResearchReport, ResearchRequest, SnapshotComparison


class ScheduleSpec(Record):
    """Define one versioned interval and bounded research request, disabled by default.

    This record does not start a timer. A caller explicitly invokes each tick;
    changing any saved field requires a new schedule version.
    """

    id: str = Field(pattern=r"^[a-z][a-z0-9_.-]{0,95}$")
    version: str = Field(
        default="1.0.0", max_length=64, pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$"
    )
    enabled: bool = False
    interval_seconds: int = Field(default=3600, ge=60, le=604800)
    request: ResearchRequest


class ScheduleResult(Record):
    """Record an immutable successful tick and its exact comparison baseline."""

    schema_version: Literal["1.0"] = "1.0"
    tick_run_id: UUID
    schedule_id: str
    schedule_version: str
    bucket_start: AwareDatetime
    config_digest: str = Field(pattern=r"^[0-9a-f]{64}$")
    previous_tick_id: UUID | None = None
    changes: SnapshotComparison
    report: ResearchReport
