"""Check execution/security semantics of the supplied GitHub workflow examples."""

from pathlib import Path
import re
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]


def workflow(name: str) -> dict[str, Any]:
    """Read one workflow as data without contacting GitHub or enforcing repo layout."""
    value = yaml.safe_load((ROOT / ".github/workflows" / name).read_text())
    assert isinstance(value, dict)
    if True in value:  # PyYAML's YAML 1.1 parser reads Actions' `on` as boolean.
        value["on"] = value.pop(True)
    return value


def test_third_party_actions_are_pinned_to_reviewable_commit_shas() -> None:
    """An upstream mutable tag cannot silently change a workflow's action code."""
    for path in (ROOT / ".github/workflows").glob("*.yml"):
        data = workflow(path.name)
        for job in data["jobs"].values():
            for step in job.get("steps", []):
                reference = step.get("uses", "")
                if reference and not reference.startswith("./"):
                    assert re.fullmatch(
                        r"[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}", reference
                    ), reference


def test_pr_ci_has_deadlines_concurrency_and_existing_check_names() -> None:
    """Stalled work is bounded while existing branch-protection check IDs survive."""
    data = workflow("ci.yml")
    assert data["permissions"] == {"contents": "read"}
    assert data["concurrency"]["cancel-in-progress"] is True
    expected = {
        "python-quality",
        "application-tests",
        "offline-evaluations",
        "documentation",
        "security",
        "service-startup",
        "quality-gate",
    }
    assert expected.issubset(data["jobs"])
    assert {"container-startup", "migrations", "generated-project"}.issubset(
        data["jobs"]
    )
    for job in data["jobs"].values():
        assert 1 <= job["timeout-minutes"] <= 30
    commands = "\n".join(
        str(step.get("run", "")) for step in data["jobs"]["security"]["steps"]
    )
    assert "bandit" in commands and "-ll" in commands
    assert "actionlint" in commands


def test_pages_workflow_keeps_scoped_write_permissions() -> None:
    """Publishing credentials stay scoped to its single deployment job."""
    data = workflow("docs-pages.yml")
    assert data["permissions"] == {"contents": "read"}
    assert data["jobs"]["deploy"]["permissions"] == {
        "contents": "read",
        "pages": "write",
        "id-token": "write",
    }
    assert data["jobs"]["deploy"]["timeout-minutes"] <= 30


def test_image_publication_requires_explicit_opt_in_and_scoped_credentials() -> None:
    """Copying this template grants no unattended registry publishing authority."""
    data = workflow("image-publish.yml")
    events = data["on"]
    assert set(events) == {"workflow_dispatch"}
    assert data["permissions"] == {"contents": "read"}
    job = data["jobs"]["publish"]
    assert "ENABLE_IMAGE_PUBLISH" in job["if"]
    assert "workflow_dispatch" in job["if"]
    assert job["environment"] == "image-publish"
    assert job["permissions"]["packages"] == "write"
    assert job["timeout-minutes"] <= 30
    builds = [
        step
        for step in job["steps"]
        if "docker/build-push-action@" in step.get("uses", "")
    ]
    assert builds and builds[0]["with"]["provenance"] == "mode=max"
    assert builds[0]["with"]["sbom"] is True
    assert any(
        "pytest" in step.get("run", "") and "container" in step["run"]
        for step in job["steps"]
    )
