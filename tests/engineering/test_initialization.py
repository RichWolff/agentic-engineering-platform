"""Verify safe source-template initialization with real application metadata."""

from pathlib import Path
import tomllib

import pytest

from app.scaffold import initialize_project

ROOT = Path(__file__).resolve().parents[2]


def test_new_project_has_its_own_metadata_and_no_delivery_history(
    tmp_path: Path,
) -> None:
    """A source copy keeps working application code while resetting identity."""
    destination = initialize_project(
        ROOT, tmp_path / "new-project", "new-agent-project"
    )
    metadata = tomllib.loads((destination / "pyproject.toml").read_text())
    assert metadata["project"]["name"] == "new-agent-project"
    assert (destination / "app/main.py").exists()
    assert not (destination / ".planning").exists()
    assert not (destination / "planning").exists()
    assert "f615f9d" not in (destination / "docs/governance/assignments.md").read_text()
    assert (destination / ".git").exists()


def test_initialization_does_not_overwrite_or_escape(tmp_path: Path) -> None:
    """Invalid names and pre-existing user directories are rejected before writes."""
    existing = tmp_path / "existing"
    existing.mkdir()
    (existing / "private.txt").write_text("user-owned")
    with pytest.raises(ValueError):
        initialize_project(ROOT, existing, "valid-project")
    with pytest.raises(ValueError):
        initialize_project(ROOT, tmp_path / "invalid", "../outside")
    assert (existing / "private.txt").read_text() == "user-owned"
    assert not (tmp_path / "invalid").exists()
