"""Characterize standard quality gates with intentionally invalid temporary code."""

from pathlib import Path
import subprocess
import sys

import pytest


@pytest.mark.parametrize(
    ("tool", "arguments", "content"),
    [
        ("ruff", ["check"], "import os\n"),
        ("black", ["--check"], "value=  1\n"),
        ("mypy", ["--strict"], "def wrong() -> str:\n    return 1\n"),
        ("bandit", ["-q", "-ll"], "eval(input())\n"),
    ],
)
def test_standard_tools_reject_invalid_code(
    tmp_path: Path, tool: str, arguments: list[str], content: str
) -> None:
    """Compiler/scanner behavior is exercised rather than asserted from YAML text."""
    fixture = tmp_path / "invalid.py"
    fixture.write_text(content)
    response = subprocess.run(
        [sys.executable, "-m", tool, *arguments, str(fixture)],
        capture_output=True,
        text=True,
    )
    assert response.returncode != 0
    assert response.stdout or response.stderr
