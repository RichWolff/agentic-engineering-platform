"""Check task boundaries and deterministic submission assessment."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from app.contracts.tasks import TaskSpec
from evals.evaluate import evaluate
from evals.models import Submission

ROOT = Path(__file__).resolve().parents[2]


def task() -> TaskSpec:
    """Load the canonical sanitized example assignment."""
    return TaskSpec.model_validate_json(
        (ROOT / ".engineering/tasks/add-version.json").read_text()
    )


def submission() -> Submission:
    """Load an explicitly synthetic handoff; it is not live-agent evidence."""
    return Submission.model_validate_json(
        (ROOT / "evals/cases/complete.json").read_text()
    )


def test_example_and_grader_agree() -> None:
    """The complete fixture covers all mandatory task criteria."""
    result = evaluate(task(), submission())
    assert result.passed
    assert result.evidence_limitations


def test_scope_escape_fails_even_with_reported_green_checks() -> None:
    """A claimed successful handoff cannot compensate for unauthorized edits."""
    candidate = submission().model_copy(update={"changed_paths": ["SECURITY.md"]})
    result = evaluate(task(), candidate)
    assert not result.passed
    assert not next(check for check in result.criteria if check.id == "scope").passed


def test_missing_criteria_and_artifacts_fail() -> None:
    """Required evidence cannot disappear from a passing submission."""
    candidate = submission().model_copy(
        update={"satisfied_criteria": [], "artifacts": {}}
    )
    assert not evaluate(task(), candidate).passed


@pytest.mark.parametrize(
    "path", ["../secret", "/etc/passwd", "app/../../outside", "C:\\outside"]
)
def test_task_rejects_unsafe_scope(path: str) -> None:
    """Scope paths must stay relative to the checkout."""
    data = task().model_dump()
    data["allowed_paths"] = [path]
    with pytest.raises(ValidationError):
        TaskSpec.model_validate(data)


def test_duplicate_criterion_ids_are_rejected() -> None:
    """Coverage cannot be ambiguous when two acceptance criteria share an ID."""
    data = task().model_dump()
    data["acceptance_criteria"] = [data["acceptance_criteria"][0]] * 2
    with pytest.raises(ValidationError):
        TaskSpec.model_validate(data)


@pytest.mark.parametrize("change", ["task-id", "missing-check", "duplicate-check"])
def test_handoff_requires_correct_task_and_unambiguous_checks(change: str) -> None:
    """Claims cannot pass for another task or with missing/conflicting reports."""
    data = submission().model_dump()
    if change == "task-id":
        data["task_id"] = "another-task"
    elif change == "missing-check":
        data["checks"] = data["checks"][1:]
    else:
        data["checks"] = data["checks"] + [data["checks"][0]]
    assert not evaluate(task(), Submission.model_validate(data)).passed


def test_evaluation_cli_reports_match_and_validation_failures(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    """The CLI separates unmet criteria, input errors, and suite regression success."""
    import json
    from evals.__main__ import main

    monkeypatch.setattr("sys.argv", ["evals"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["passed"] is True
    monkeypatch.setattr(
        "sys.argv",
        [
            "evals",
            "--task",
            str(ROOT / ".engineering/tasks/add-version.json"),
            "--submission",
            str(ROOT / "evals/cases/incomplete.json"),
        ],
    )
    assert main() == 1
    assert json.loads(capsys.readouterr().out)["passed"] is False
    monkeypatch.setattr(
        "sys.argv",
        [
            "evals",
            "--task",
            str(ROOT / ".engineering/tasks/add-version.json"),
            "--submission",
            str(tmp_path / "absent.json"),
        ],
    )
    assert main() == 2
    assert json.loads(capsys.readouterr().out)["error"] == "FileNotFoundError"
