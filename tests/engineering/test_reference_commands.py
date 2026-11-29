"""Verify offline catalogs, complete reference generation and component CLI adapters."""

import json
from pathlib import Path

from fastapi.testclient import TestClient
from typer.testing import CliRunner

from app.cli import cli
from app.main import create_app
from app.scaffold import initialize_project

ROOT = Path(__file__).resolve().parents[2]


def test_offline_reference_generation_is_complete_and_deterministic(
    tmp_path: Path,
) -> None:
    """Catalog/schema/API/help generation requires no model, database or MCP session."""
    runner = CliRunner()
    destination = tmp_path / "reference"
    result = runner.invoke(cli, ["docs", "generate", "--output", str(destination)])
    assert result.exit_code == 0, result.output
    assert (destination / "index.md").is_file()
    assert (
        "/research" in json.loads((destination / "openapi.json").read_text())["paths"]
    )
    assert "workflow" in (destination / "cli.md").read_text()
    before = {
        p.relative_to(destination): p.read_bytes()
        for p in destination.rglob("*")
        if p.is_file()
    }
    assert (
        runner.invoke(cli, ["docs", "generate", "--output", str(destination)]).exit_code
        == 0
    )
    assert before == {
        p.relative_to(destination): p.read_bytes()
        for p in destination.rglob("*")
        if p.is_file()
    }
    listed = runner.invoke(cli, ["list", "tools"])
    assert listed.exit_code == 0, listed.output
    assert any(item["id"] == "web.fetch" for item in json.loads(listed.stdout))
    with TestClient(create_app()) as client:
        assert client.get("/capabilities").status_code == 200
        assert any(
            item["id"] == "website.research"
            for item in client.get("/capabilities").json()
        )


def test_scaffold_command_creates_working_source_without_overwrite(
    tmp_path: Path,
) -> None:
    """CLI generation uses the shared safe generator in a fresh owned source repo."""
    project = initialize_project(ROOT, tmp_path / "project", "new-agent")
    runner = CliRunner()
    result = runner.invoke(
        cli, ["scaffold", "tool", "normalize-example", "--root", str(project)]
    )
    assert result.exit_code == 0, result.output
    files = json.loads(result.stdout)
    assert any(str(item).endswith(".py") for item in files)
    repeated = runner.invoke(
        cli, ["scaffold", "tool", "normalize-example", "--root", str(project)]
    )
    assert repeated.exit_code == 2
