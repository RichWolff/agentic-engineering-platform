"""Ensure credential-free default tests cannot migrate an ambient operator dataset."""

import os
from pathlib import Path
import subprocess
import sys


def test_default_suite_ignores_ambient_application_configuration(
    tmp_path: Path,
) -> None:
    """A nested unconfigured-API check must not honor the host's service root."""
    root = tmp_path / "ambient-state"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "tests/api/test_research.py::test_unconfigured_execution_is_explicit_without_breaking_health",
            "--no-cov",
            "-q",
        ],
        cwd=Path(__file__).resolve().parents[2],
        env={**os.environ, "AGENT_STATE_ROOT": str(root), "AGENT_FIXTURE": "1"},
        text=True,
        capture_output=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert not root.exists()
