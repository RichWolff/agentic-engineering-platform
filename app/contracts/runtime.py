"""Versioned capability and operational run contracts, separate from history."""

from datetime import datetime
from enum import StrEnum
import re
from typing import Literal, Self
from uuid import UUID

from jsonschema import Draft202012Validator, SchemaError
from pydantic import AwareDatetime, Field, JsonValue, field_validator, model_validator

from app.contracts.artifacts import ArtifactRef
from app.contracts.records import Record

Identifier = str


class ErrorCode(StrEnum):
    """Public failure categories with no underlying exception text."""

    INVALID_CONFIG = "invalid_config"
    DUPLICATE_CAPABILITY = "duplicate_capability"
    UNKNOWN_CAPABILITY = "unknown_capability"
    AMBIGUOUS_CAPABILITY = "ambiguous_capability"
    SCHEMA_DRIFT = "schema_drift"
    PERMISSION_DENIED = "permission_denied"
    INVALID_GRAPH = "invalid_graph"
    INVALID_STATE = "invalid_state"
    NOT_FOUND = "not_found"
    IDEMPOTENCY_CONFLICT = "idempotency_conflict"
    STEP_FAILED = "step_failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"
    BUDGET_EXCEEDED = "budget_exceeded"
    STORAGE_UNAVAILABLE = "storage_unavailable"


class RunStatus(StrEnum):
    """Operational run transitions, not the legacy completed-history schema."""

    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class StepStatus(StrEnum):
    """A checkpointed step can additionally be skipped by an explicit route."""

    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    SKIPPED = "skipped"


class ExecutionLimits(Record):
    """Bound the small step helper and upstream agent request/tool execution."""

    max_steps: int = Field(default=16, ge=1, le=128)
    max_concurrency: int = Field(default=4, ge=1, le=32)
    timeout_seconds: float = Field(default=60, gt=0, le=3600)
    max_tool_calls: int = Field(default=20, ge=1, le=1000)
    max_model_requests: int = Field(default=10, ge=1, le=100)
    max_tokens: int = Field(default=10000, ge=1, le=1000000)


class CapabilityManifest(Record):
    """Describe one approved version of a tool, skill, workflow or integration."""

    id: str = Field(pattern=r"^[a-z][a-z0-9_.-]{0,95}$")
    version: str = Field(pattern=r"^\d+\.\d+\.\d+(?:-[a-zA-Z0-9.-]+)?$")
    kind: Literal["tool", "skill", "workflow", "agent", "integration"]
    description: str = Field(min_length=1)
    input_schema: dict[str, JsonValue]
    output_schema: dict[str, JsonValue]
    permissions: tuple[str, ...] = ()
    side_effect: Literal["none", "read", "write"] = "none"
    timeout_seconds: float = Field(default=30, gt=0, le=3600)
    retryable: bool = False
    docs_ref: str = Field(min_length=1)

    @field_validator("input_schema", "output_schema")
    @classmethod
    def valid_schema(cls, schema: dict[str, JsonValue]) -> dict[str, JsonValue]:
        """Reject malformed declarations before any capability executes."""
        try:
            Draft202012Validator.check_schema(schema)
        except SchemaError:
            raise ValueError("invalid JSON Schema") from None
        return schema

    @model_validator(mode="after")
    def safe_retry(self) -> Self:
        """Never automatically retry a declared mutation."""
        if self.side_effect == "write" and self.retryable:
            raise ValueError("mutations cannot opt into automatic retry")
        return self


class AgentSpec(Record):
    """Select explicit tool IDs and a model profile for one bounded agent."""

    id: str = Field(pattern=r"^[a-z][a-z0-9_.-]{0,95}$")
    version: str = Field(pattern=r"^\d+\.\d+\.\d+(?:-[a-zA-Z0-9.-]+)?$")
    model_profile: str = Field(min_length=1)
    tool_ids: tuple[str, ...] = ()
    tool_versions: dict[str, str] = Field(default_factory=dict)
    instructions: str = Field(min_length=1)
    permissions: tuple[str, ...] = ()
    limits: ExecutionLimits = Field(default_factory=ExecutionLimits)

    @model_validator(mode="after")
    def unambiguous_selection(self) -> Self:
        """Reject duplicate or ignored capability/version declarations."""
        if len(self.tool_ids) != len(set(self.tool_ids)) or len(
            self.permissions
        ) != len(set(self.permissions)):
            raise ValueError("selected tools and permissions must be unique")
        if not set(self.tool_versions).issubset(self.tool_ids):
            raise ValueError("tool versions must refer to selected tool IDs")
        if any(
            re.fullmatch(r"\d+\.\d+\.\d+(?:-[a-zA-Z0-9.-]+)?", version) is None
            for version in self.tool_versions.values()
        ):
            raise ValueError("selected tool versions must be semantic versions")
        return self


class DependencyBinding(Record):
    """Bind a local input to a dependency output without evaluating expressions."""

    step_id: str = Field(min_length=1)
    output_path: tuple[str | int, ...] = ()


class StepSpec(Record):
    """Identify a trusted injected step and its explicit dependency bindings."""

    id: str = Field(pattern=r"^[a-z][a-z0-9_.-]{0,95}$")
    capability_id: str = Field(pattern=r"^[a-z][a-z0-9_.-]{0,95}$")
    capability_version: str = Field(
        default="1.0.0", pattern=r"^\d+\.\d+\.\d+(?:-[a-zA-Z0-9.-]+)?$"
    )
    depends_on: tuple[str, ...] = ()
    bindings: dict[str, DependencyBinding] = Field(default_factory=dict)
    timeout_seconds: float = Field(default=30, gt=0, le=3600)
    retryable: bool = False
    max_attempts: int = Field(default=1, ge=1, le=3)
    side_effect: Literal["none", "read", "write"] = "none"

    @model_validator(mode="after")
    def explicit_retries(self) -> Self:
        """Retries need explicit eligibility and may not repeat mutations."""
        if self.max_attempts > 1 and (
            not self.retryable or self.side_effect == "write"
        ):
            raise ValueError("automatic retries require an eligible non-write step")
        if len(self.depends_on) != len(set(self.depends_on)):
            raise ValueError("dependencies must be unique")
        return self


class StepSnapshot(Record):
    """A persisted step attempt/checkpoint, never a model conversation."""

    run_id: UUID
    spec: StepSpec
    status: StepStatus
    attempts: int = Field(ge=0)
    output: JsonValue = None
    error_code: ErrorCode | None = None
    started_at: AwareDatetime | None = None
    finished_at: AwareDatetime | None = None


class RunSnapshot(Record):
    """Version-one operational state with immutable sanitized input/config."""

    schema_version: Literal[1] = 1
    id: UUID
    trace_id: UUID
    owner: str
    workflow_id: str
    workflow_version: str
    idempotency_key: str | None = None
    status: RunStatus
    request: dict[str, JsonValue]
    configuration: dict[str, JsonValue]
    output: JsonValue = None
    artifacts: list[ArtifactRef] = Field(default_factory=list)
    error_code: ErrorCode | None = None
    created_at: AwareDatetime
    updated_at: AwareDatetime
    steps: list[StepSnapshot] = Field(default_factory=list)


def aware_utc(value: datetime) -> datetime:
    """Normalize SQLite's timezone-free UTC values when reading state."""
    from datetime import UTC

    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)
