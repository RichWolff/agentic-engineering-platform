"""Drive the packaged CLI through a real persisted fixture workflow."""

import json
from pathlib import Path

from typer.testing import CliRunner

from app.cli import cli

runner = CliRunner()


def test_cli_workflow_and_run_inspection(tmp_path: Path) -> None:
    """The CLI executes the shared service and exposes its persisted result."""
    result = runner.invoke(
        cli,
        [
            "workflow",
            "run",
            "--fixture",
            "--state-root",
            str(tmp_path / "state"),
            "--seed",
            "https://fixture.example/",
            "--objective",
            "Find refund period",
            "--idempotency-key",
            "cli-one",
        ],
    )
    assert result.exit_code == 0, result.output
    report = json.loads(result.stdout)
    assert report["claims"]
    assert report["mode"] == "model-double"
    inspected = runner.invoke(
        cli,
        ["runs", "inspect", report["run_id"], "--state-root", str(tmp_path / "state")],
    )
    assert inspected.exit_code == 0, inspected.output
    assert json.loads(inspected.stdout)["status"] == "succeeded"
    assert json.loads(inspected.stdout)["artifacts"]


def test_cli_validation_is_safe(tmp_path: Path) -> None:
    """Unsafe URLs fail before fetching without printing a traceback or key."""
    result = runner.invoke(
        cli,
        [
            "workflow",
            "run",
            "--fixture",
            "--state-root",
            str(tmp_path / "state"),
            "--seed",
            "http://127.0.0.1/",
            "--objective",
            "Read metadata",
        ],
    )
    assert result.exit_code == 2
    assert "invalid_request" in result.output
    assert "Traceback" not in result.output


def test_cli_migration_and_document_analysis(tmp_path: Path) -> None:
    """Operational setup and pure document skills are callable without a server."""
    migrated = runner.invoke(cli, ["migrate", "--state-root", str(tmp_path / "state")])
    assert migrated.exit_code == 0, migrated.output
    assert json.loads(migrated.stdout)["revision"] == "0002_artifacts"
    document = tmp_path / "input.json"
    document.write_text(
        json.dumps(
            {
                "objective": "Find refund period",
                "documents": [
                    {
                        "id": "s1",
                        "url": "https://fixture.example/",
                        "title": "Policy",
                        "text": "Refunds are available within 30 days.",
                        "content_hash": "a" * 64,
                        "retrieved_at": "2026-01-01T00:00:00Z",
                    }
                ],
            }
        )
    )
    analyzed = runner.invoke(cli, ["analyze", str(document)])
    assert analyzed.exit_code == 0, analyzed.output
    assert (
        json.loads(analyzed.stdout)["claims"][0]["quote"]
        == "Refunds are available within 30 days."
    )


def test_resume_accepts_the_same_explicit_configuration(tmp_path: Path) -> None:
    """Operator recovery can supply the same profile file used by execution."""
    started = runner.invoke(
        cli,
        [
            "workflow",
            "run",
            "--fixture",
            "--state-root",
            str(tmp_path / "state"),
            "--seed",
            "https://fixture.example/",
            "--objective",
            "Find refund period",
        ],
    )
    assert started.exit_code == 0, started.output
    report = json.loads(started.stdout)
    config = tmp_path / "app.toml"
    config.write_text("")
    resumed = runner.invoke(
        cli,
        [
            "runs",
            "resume",
            report["run_id"],
            "--state-root",
            str(tmp_path / "state"),
            "--fixture",
            "--config",
            str(config),
        ],
    )
    assert resumed.exit_code == 0, resumed.output
    assert json.loads(resumed.stdout)["run_id"] == report["run_id"]
