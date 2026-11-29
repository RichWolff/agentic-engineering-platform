"""Verify the starter's installable CLI, readiness, and explicit configuration."""

import json
from pathlib import Path
import tomllib

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.config.runtime import AppSettings
from app.main import create_app


def test_readiness_is_available_without_external_credentials() -> None:
    """Local readiness reports available core service dependencies only."""
    with TestClient(create_app()) as client:
        response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_outer_configuration_rejects_unknown_keys() -> None:
    """A misspelled application configuration section must not silently disappear."""
    with pytest.raises(ValidationError):
        AppSettings.model_validate({"unknown_section": {}})


def test_doctor_is_a_credential_free_cli() -> None:
    """The installed CLI exposes meaningful diagnostics and help exit codes."""
    from typer.testing import CliRunner
    from app.cli import cli

    runner = CliRunner()
    response = runner.invoke(cli, ["doctor"])
    assert response.exit_code == 0
    assert json.loads(response.stdout)["status"] == "ok"
    assert runner.invoke(cli, ["--help"]).exit_code == 0
    assert runner.invoke(cli, ["unknown-command"]).exit_code != 0


def test_application_imports_outside_source(tmp_path: Path) -> None:
    """Generated applications install their own code instead of relying on cwd."""
    import subprocess
    import sys

    project_name = str(
        tomllib.loads(
            (Path(__file__).resolve().parents[2] / "pyproject.toml").read_text()
        )["project"]["name"]
    )
    response = subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            f"import app; from importlib.metadata import version; print(version({project_name!r}))",
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert response.returncode == 0, response.stderr
