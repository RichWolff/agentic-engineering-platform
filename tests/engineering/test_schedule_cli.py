"""Exercise explicit schedule ticking through the same research service."""

import json
from pathlib import Path

from typer.testing import CliRunner
from app.cli import cli


def test_schedule_cli_requires_enablement_and_persists_a_tick(tmp_path: Path) -> None:
    """No background schedule starts by reading a disabled schedule file."""
    runner = CliRunner()
    spec = tmp_path / "schedule.json"
    data = {
        "id": "watch-policy",
        "enabled": False,
        "interval_seconds": 3600,
        "request": {
            "objective": "Find refund period",
            "seed_urls": ["https://fixture.example/"],
        },
    }
    spec.write_text(json.dumps(data))
    denied = runner.invoke(
        cli,
        [
            "schedule",
            "tick",
            str(spec),
            "--fixture",
            "--state-root",
            str(tmp_path / "state"),
        ],
    )
    assert denied.exit_code == 2
    assert "invalid_config" in denied.output
    data["enabled"] = True
    spec.write_text(json.dumps(data))
    result = runner.invoke(
        cli,
        [
            "schedule",
            "tick",
            str(spec),
            "--fixture",
            "--state-root",
            str(tmp_path / "state"),
        ],
    )
    assert result.exit_code == 0, result.output
    output = json.loads(result.stdout)
    assert output["report"]["claims"]
    assert output["changes"]["added"]
    replay = runner.invoke(
        cli,
        [
            "schedule",
            "tick",
            str(spec),
            "--fixture",
            "--state-root",
            str(tmp_path / "state"),
        ],
    )
    assert replay.exit_code == 0, replay.output
    assert json.loads(replay.stdout)["tick_run_id"] == output["tick_run_id"]
