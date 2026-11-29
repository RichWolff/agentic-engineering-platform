"""Run the synthetic regression suite or grade one declared handoff offline."""

import argparse
import asyncio
import tempfile
import json
from pathlib import Path

from app.runtime.errors import RuntimeFailure
from evals.runtime import run_suite, EvalSummary

from app.contracts.tasks import TaskSpec
from evals.evaluate import evaluate
from evals.models import Submission

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    """Emit JSON to stdout; exit nonzero for invalid input or unmet criteria."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=Path)
    parser.add_argument("--submission", type=Path)
    parser.add_argument(
        "--runtime",
        action="store_true",
        help="Measure actual offline application controls only.",
    )
    parser.add_argument(
        "--state-root",
        type=Path,
        help="Explicit external path to retain runtime evidence.",
    )
    arguments = parser.parse_args()
    if arguments.runtime and (arguments.task or arguments.submission):
        parser.error("runtime controls are separate from handoff submission grading")
    if arguments.state_root and not arguments.runtime:
        parser.error("--state-root is used with --runtime")
    if bool(arguments.task) != bool(arguments.submission):
        parser.error("--task and --submission must be supplied together")

    def runtime() -> EvalSummary:
        if arguments.state_root:
            return asyncio.run(run_suite(arguments.state_root))
        with tempfile.TemporaryDirectory(prefix="agent-runtime-evals-") as directory:
            return asyncio.run(run_suite(Path(directory)))

    try:
        if arguments.runtime:
            measured = runtime()
            print(measured.model_dump_json(indent=2))
            return 0 if measured.passed else 1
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
        measured = runtime()
        passed = all(case["matched"] for case in cases) and measured.passed
        print(
            json.dumps(
                {
                    "suite": "synthetic-handoff-regression",
                    "runtime": measured.model_dump(mode="json"),
                    "evidence_retention": "Temporary runtime evidence is deleted on exit; use --runtime --state-root to retain it.",
                    "passed": passed,
                    "cases": cases,
                },
                indent=2,
            )
        )
        return 0 if passed else 1
    except (OSError, ValueError, RuntimeFailure) as error:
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
