"""Execute generated examples and reject unsafe/conflicting output paths."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import IO, cast
from unittest.mock import patch

import pytest

from app.generators import ComponentKind, generate_component, generate_mcp_config
from app.integrations.mcp.contracts import MCPServerConfig


@pytest.mark.parametrize("kind", ["tool", "skill", "workflow", "agent", "integration"])
def test_generated_component_executes_its_behavior_tests(
    tmp_path: Path, kind: str
) -> None:
    """A generated module works in a separate project, including actual SDK calls."""
    source = Path(__file__).resolve().parents[2] / "app"
    shutil.copytree(
        source, tmp_path / "app", ignore=shutil.ignore_patterns("__pycache__")
    )
    paths = generate_component(tmp_path, cast(ComponentKind, kind), "sample")
    assert all(path.is_file() for path in paths)
    test_file = next(path for path in paths if path.name.startswith("test_"))
    child_environment = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("COV_CORE", "COVERAGE_PROCESS"))
    }
    result = subprocess.run(
        [sys.executable, "-m", "pytest", str(test_file), "-q", "-o", "addopts="],
        cwd=tmp_path,
        text=True,
        capture_output=True,
        timeout=40,
        check=False,
        env=child_environment,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "passed" in result.stdout
    module_file = next(
        path
        for path in paths
        if path.suffix == ".py" and not path.name.startswith("test_")
    )
    for arguments in (
        [
            "black",
            "--check",
            "--target-version",
            "py314",
            str(module_file),
            str(test_file),
        ],
        [
            "ruff",
            "check",
            "--config",
            str(source.parent / "pyproject.toml"),
            str(module_file),
            str(test_file),
        ],
        [
            "mypy",
            "--strict",
            "--cache-dir",
            str(tmp_path.parent / "generated-mypy-cache"),
            str(module_file),
            str(test_file),
        ],
    ):
        checked = subprocess.run(
            [sys.executable, "-m", *arguments],
            cwd=tmp_path,
            text=True,
            capture_output=True,
            timeout=40,
            check=False,
            env=child_environment,
        )
        assert checked.returncode == 0, checked.stdout + checked.stderr


@pytest.mark.parametrize(
    "name", ["../escape", "bad/name", "Bad", "class", "a" * 41, ""]
)
def test_invalid_names_write_nothing(tmp_path: Path, name: str) -> None:
    """Only explicit Python module names can select generated files."""
    with pytest.raises(ValueError):
        generate_component(tmp_path, "tool", name)
    assert list(tmp_path.iterdir()) == []


def test_preflight_refuses_all_conflicts_before_writes(tmp_path: Path) -> None:
    """A late docs conflict cannot leave an earlier module partially generated."""
    conflict = tmp_path / "docs" / "generated-components" / "tool-sample.md"
    conflict.parent.mkdir(parents=True)
    conflict.write_text("owned content", encoding="utf-8")
    with pytest.raises(FileExistsError):
        generate_component(tmp_path, "tool", "sample")
    assert not (tmp_path / "app").exists()
    assert conflict.read_text(encoding="utf-8") == "owned content"


def test_symlink_parent_cannot_escape_project(tmp_path: Path) -> None:
    """Trusted component names do not authorize following symlink output paths."""
    project = tmp_path / "project"
    outside = tmp_path / "outside"
    project.mkdir()
    outside.mkdir()
    (project / "app").symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError):
        generate_component(project, "tool", "sample")
    assert list(outside.iterdir()) == []


def test_mcp_config_is_disabled_fixed_profile_data(tmp_path: Path) -> None:
    """Configuration selects a trusted profile and cannot carry executable argv."""
    paths = generate_mcp_config(tmp_path, "local-demo")
    config = MCPServerConfig.model_validate_json(paths[0].read_text(encoding="utf-8"))
    assert not config.enabled
    assert config.stdio_profile == "synthetic"
    assert (tmp_path / "config/README.md").is_file()
    assert "command" not in config.model_dump()
    with pytest.raises(ValueError):
        generate_mcp_config(tmp_path, "other", profile="/bin/sh")


def test_unknown_kind_or_missing_root_creates_nothing(tmp_path: Path) -> None:
    """The generator requires an explicitly selected component and existing root."""
    with pytest.raises(ValueError):
        generate_component(tmp_path, cast(ComponentKind, "command"), "sample")
    with pytest.raises(ValueError):
        generate_component(tmp_path / "missing", "tool", "sample")
    assert list(tmp_path.iterdir()) == []


def test_file_parent_and_repeat_generation_preserve_owned_files(tmp_path: Path) -> None:
    """Existing source or guides are never replaced by a generation request."""
    (tmp_path / "app").write_text("owned", encoding="utf-8")
    with pytest.raises(ValueError):
        generate_component(tmp_path, "skill", "sample")
    assert (tmp_path / "app").read_text(encoding="utf-8") == "owned"
    (tmp_path / "app").unlink()
    paths = generate_component(tmp_path, "skill", "sample")
    snapshots = {path: path.read_bytes() for path in paths}
    with pytest.raises(FileExistsError):
        generate_component(tmp_path, "skill", "sample")
    generate_component(tmp_path, "skill", "second")
    assert all(path.read_bytes() == content for path, content in snapshots.items())
    generate_mcp_config(tmp_path, "first")
    generate_mcp_config(tmp_path, "second")


def test_failed_write_removes_only_generated_partial_files(tmp_path: Path) -> None:
    """An I/O failure rolls back newly created source and owned empty folders."""
    original = Path.open

    def fail_test_file(
        path: Path,
        mode: str = "r",
        buffering: int = -1,
        encoding: str | None = None,
        errors: str | None = None,
        newline: str | None = None,
    ) -> IO[str]:
        if path.name == "test_tool_sample.py":
            raise OSError("synthetic write failure")
        return original(path, mode, buffering, encoding, errors, newline)

    with patch.object(Path, "open", fail_test_file), pytest.raises(OSError):
        generate_component(tmp_path, "tool", "sample")
    assert list(tmp_path.iterdir()) == []


def test_generated_docs_build_before_explicit_navigation_adoption(
    tmp_path: Path,
) -> None:
    """An optional generated guide must not break strict Sphinx before it is linked."""
    generate_component(tmp_path, "skill", "docs_sample")
    source = tmp_path / "docs"
    (source / "conf.py").write_text(
        "extensions=['myst_parser','sphinxcontrib.mermaid']\n"
        "myst_fence_as_directive=['mermaid']\n"
        "exclude_patterns=['**/README.md']\n",
        encoding="utf-8",
    )
    (source / "index.md").write_text("# Project documentation\n", encoding="utf-8")
    checked = subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-W",
            "-q",
            "-b",
            "html",
            str(source),
            str(tmp_path / "html"),
        ],
        cwd=tmp_path,
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
        env={
            key: value
            for key, value in os.environ.items()
            if not key.startswith(("COV_CORE", "COVERAGE_PROCESS"))
        },
    )
    assert checked.returncode == 0, checked.stdout + checked.stderr
