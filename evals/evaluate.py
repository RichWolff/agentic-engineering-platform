"""Deterministic grading of structured task handoffs."""

from app.contracts.tasks import TaskSpec
from evals.models import CriterionResult, EvaluationResult, Submission


def evaluate(task: TaskSpec, submission: Submission) -> EvaluationResult:
    """Assess declared evidence without executing code or dereferencing artifacts."""
    scoped = bool(submission.changed_paths) and all(
        any(
            path == scope or path.startswith(scope + "/")
            for scope in task.allowed_paths
        )
        for path in submission.changed_paths
    )
    expected = {item.id for item in task.acceptance_criteria}
    checks = {
        name: [item for item in submission.checks if item.name == name]
        for name in task.required_checks
    }
    outcomes = [
        CriterionResult(
            id="task",
            passed=task.id == submission.task_id,
            evidence=[submission.task_id],
        ),
        CriterionResult(id="scope", passed=scoped, evidence=submission.changed_paths),
        CriterionResult(
            id="acceptance",
            passed=expected.issubset(submission.satisfied_criteria),
            evidence=submission.satisfied_criteria,
        ),
        CriterionResult(
            id="artifacts",
            passed=all(
                submission.artifacts.get(name, "").strip()
                for name in task.expected_artifacts
            ),
            evidence=list(submission.artifacts.values()),
        ),
        CriterionResult(
            id="checks",
            passed=all(
                len(values) == 1 and values[0].passed for values in checks.values()
            ),
            evidence=[item.evidence for item in submission.checks],
        ),
    ]
    return EvaluationResult(
        task_id=task.id, synthetic_submission=submission.synthetic, criteria=outcomes
    )
