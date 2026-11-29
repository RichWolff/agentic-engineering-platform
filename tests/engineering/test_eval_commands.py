"""Verify required offline CI evaluations include measured application behavior."""

import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def test_default_evaluation_command_includes_runtime_controls() -> None:
    """The default CI entry point must assess more than handoff declarations."""
    result = subprocess.run(
        [sys.executable, "-m", "evals"], cwd=ROOT, text=True, capture_output=True
    )
    assert result.returncode == 0, result.stderr
    output = json.loads(result.stdout)
    assert output["passed"]
    assert output["runtime"]["passed"]
    assert len(output["runtime"]["cases"]) == 11
    assert output["runtime"]["citation_precision"] == 1.0


def test_runtime_evaluation_command_persists_explicit_evidence(tmp_path: Path) -> None:
    """Operator-selected evidence survives the command instead of using repo data."""
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "evals",
            "--runtime",
            "--state-root",
            str(tmp_path / "evidence"),
        ],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    assert result.returncode == 0, result.stderr
    output = json.loads(result.stdout)
    assert output["passed"]
    assert output["artifact"]
    assert list((tmp_path / "evidence").rglob("state.sqlite3"))
