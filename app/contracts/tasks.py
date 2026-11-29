"""Typed coding assignments, independent of any scheduler or model."""

from typing import Self

from pydantic import Field, field_validator, model_validator

from app.contracts.records import Record, relative_path


class AcceptanceCriterion(Record):
    """Name one independently assessable task outcome."""

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    description: str = Field(min_length=1)


class TaskSpec(Record):
    """Describe authorized work and the evidence expected in its handoff."""

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    goal: str = Field(min_length=1)
    owner: str = Field(min_length=1)
    role: str = Field(min_length=1)
    allowed_paths: list[str] = Field(min_length=1)
    acceptance_criteria: list[AcceptanceCriterion] = Field(min_length=1)
    skill: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    expected_artifacts: list[str] = Field(min_length=1)
    required_checks: list[str] = Field(min_length=1)

    @field_validator("allowed_paths")
    @classmethod
    def validate_paths(cls, values: list[str]) -> list[str]:
        """Use exact files or directory prefixes, not shell globs."""
        return [relative_path(value) for value in values]

    @model_validator(mode="after")
    def unique_criteria(self) -> Self:
        """Reject ambiguous duplicate criterion identifiers."""
        ids = [criterion.id for criterion in self.acceptance_criteria]
        if len(ids) != len(set(ids)):
            raise ValueError("acceptance criterion IDs must be unique")
        return self
