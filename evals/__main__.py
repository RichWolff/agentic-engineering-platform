"""Run the synthetic regression suite or grade one declared handoff offline."""

import argparse
import json
from pathlib import Path

from pydantic import ValidationError

from app.contracts.tasks import TaskSpec
from evals.evaluate import evaluate
from evals.models import Submission

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    """Emit JSON to stdout; exit nonzero for invalid input or unmet criteria."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=Path)
    parser.add_argument("--submission", type=Path)
    arguments = parser.parse_args()
    if bool(arguments.task) != bool(arguments.submission):
        parser.error("--task and --submission must be supplied together")
    try:
        task = TaskSpec.model_validate_json(
            (arguments.task or ROOT / ".engineering/tasks/add-version.json").read_text()
        )
        if arguments.submission:
            result = evaluate(
                task, Submission.model_validate_json(arguments.submission.read_text())
            )
            print(result.model_dump_json(indent=2))
            return 0 if result.passed else 1
        cases = []
        for name, expected in [("complete", True), ("incomplete", False)]:
            submission = Submission.model_validate_json(
                (ROOT / f"evals/cases/{name}.json").read_text()
            )
            result = evaluate(task, submission)
            cases.append(
                {
                    "case": name,
                    "expected_pass": expected,
                    "matched": result.passed == expected,
                    "result": result.model_dump(mode="json"),
                }
            )
        passed = all(case["matched"] for case in cases)
        print(
            json.dumps(
                {
                    "suite": "synthetic-handoff-regression",
                    "passed": passed,
                    "cases": cases,
                },
                indent=2,
            )
        )
        return 0 if passed else 1
    except (OSError, ValidationError) as error:
        print(
            json.dumps(
                {
                    "error": type(error).__name__,
                    "message": "Input could not be read or validated.",
                }
            )
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
