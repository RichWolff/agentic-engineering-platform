"""Explicit run metadata, separate from credentials and curated knowledge."""

from typing import Literal, Self
from uuid import UUID, uuid4

from pydantic import AwareDatetime, Field, JsonValue, model_validator

from app.contracts.records import Record


class RunRecord(Record):
    """Persist a completed run without provider/environment configuration."""

    id: UUID = Field(default_factory=uuid4)
    task_id: str = Field(min_length=1)
    task_input: dict[str, JsonValue]
    output: JsonValue = None
    started_at: AwareDatetime
    finished_at: AwareDatetime
    status: Literal["succeeded", "failed"]
    error_type: str | None = None

    @model_validator(mode="after")
    def ordered_times(self) -> Self:
        """Prevent inconsistent timestamps and failure descriptions."""
        if self.finished_at < self.started_at:
            raise ValueError("run cannot finish before it starts")
        if (self.status == "failed") != (self.error_type is not None):
            raise ValueError("only failed runs must name their error type")
        return self
