"""Exercise explicit discovery and separate approval through the operator CLI."""

import json
from pathlib import Path

from typer.testing import CliRunner
from app.cli import cli


def test_cli_mcp_discovery_does_not_approve_calls(tmp_path: Path) -> None:
    """The real stdio fixture is discoverable, but an unapproved call stays denied."""
    runner = CliRunner()
    config = tmp_path / "server.json"
    config.write_text(
        json.dumps(
            {
                "id": "fixture",
                "enabled": True,
                "transport": "stdio",
                "stdio_profile": "synthetic",
            }
        )
    )
    discovered = runner.invoke(cli, ["mcp", "discover", str(config)])
    assert discovered.exit_code == 0, discovered.output
    tools = json.loads(discovered.stdout)
    echo = next(item for item in tools if item["id"] == "fixture.echo")
    arguments = tmp_path / "args.json"
    arguments.write_text('{"text":"hello"}')
    denied = runner.invoke(
        cli, ["mcp", "test", str(config), "fixture.echo", "--arguments", str(arguments)]
    )
    assert denied.exit_code == 2
    assert "permission_denied" in denied.output
    approvals = tmp_path / "approved.json"
    approvals.write_text(json.dumps({echo["id"]: echo["schema_hash"]}))
    called = runner.invoke(
        cli,
        [
            "mcp",
            "test",
            str(config),
            "fixture.echo",
            "--arguments",
            str(arguments),
            "--approvals",
            str(approvals),
        ],
    )
    assert called.exit_code == 0, called.output
    assert json.loads(called.stdout)["structured_content"] == {"text": "hello"}
