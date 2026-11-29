"""Submission and evaluation contracts with explicit evidence limitations."""

from pydantic import Field, computed_field, field_validator

from app.contracts.records import Record, relative_path


class CheckEvidence(Record):
    """A submitter's declared check outcome and evidence reference."""

    name: str = Field(min_length=1)
    passed: bool
    evidence: str = Field(min_length=1)


class Submission(Record):
    """Assessable handoff data, not independently verified execution evidence."""

    task_id: str = Field(min_length=1)
    synthetic: bool = False
    changed_paths: list[str]
    satisfied_criteria: list[str]
    artifacts: dict[str, str]
    checks: list[CheckEvidence]

    @field_validator("changed_paths")
    @classmethod
    def safe_changed_paths(cls, values: list[str]) -> list[str]:
        """Reject traversal before scope comparisons."""
        return [relative_path(value) for value in values]


class CriterionResult(Record):
    """One mandatory assessment and its evidence references."""

    id: str
    passed: bool
    evidence: list[str]


class EvaluationResult(Record):
    """Report mandatory outcomes without claiming approval or live performance."""

    task_id: str
    synthetic_submission: bool
    criteria: list[CriterionResult]
    evidence_limitations: list[str] = Field(
        default_factory=lambda: [
            "Submitted paths, artifacts, and check outcomes are declarations, not independent execution verification.",
            "Synthetic examples test the rubric; they do not measure live-agent performance.",
            "Human usability review and independent approval remain separate.",
        ]
    )

    @computed_field  # type: ignore[prop-decorator]  # Pydantic serializes this property.
    @property
    def passed(self) -> bool:
        """Pass only when every mandatory assessment succeeds."""
        return bool(self.criteria) and all(item.passed for item in self.criteria)
