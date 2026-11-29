"""Verify downstream smoke setup preserves user files and reports failures honestly."""

from pathlib import Path
import subprocess

import pytest

from scripts.smoke_generated_project import verify_generated_project

ROOT = Path(__file__).resolve().parents[2]


def test_generated_smoke_stops_on_failed_bootstrap(tmp_path: Path) -> None:
    """No demo or verification success is claimed after a real command fails."""
    called: list[tuple[list[str], Path]] = []

    def fail(command: list[str], cwd: Path) -> None:
        called.append((command, cwd))
        raise subprocess.CalledProcessError(7, command)

    with pytest.raises(subprocess.CalledProcessError):
        verify_generated_project(ROOT, tmp_path / "new", run=fail)
    assert len(called) == 1
    assert (tmp_path / "new/app/main.py").exists()
    assert not (tmp_path / "new/planning").exists()


def test_generated_smoke_refuses_existing_destination(tmp_path: Path) -> None:
    """The smoke command never deletes an existing generated project."""
    existing = tmp_path / "owned"
    existing.mkdir()
    (existing / "private").write_text("preserve")
    with pytest.raises(ValueError):
        verify_generated_project(ROOT, existing)
    assert (existing / "private").read_text() == "preserve"
