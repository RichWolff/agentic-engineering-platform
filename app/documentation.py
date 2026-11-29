"""Build complete application references offline from explicit source contracts."""

import json
from pathlib import Path

from typer.core import TyperGroup
from typer.testing import CliRunner
from typer.main import get_command

from app.catalog import generate_reference


def generate_documentation(output: Path) -> list[Path]:
    """Generate catalog/schema/graphs, OpenAPI and CLI help without application I/O.

    The destination is a trusted disposable build directory. No provider client,
    database, MCP session or process is opened. Regeneration is deterministic.
    """
    from app.cli import cli
    from app.main import create_app

    paths = generate_reference(output)
    command = get_command(cli)
    help_sections = [
        "# CLI reference",
        "",
        "Generated offline. State paths, approvals and live execution are always explicit.",
        "",
    ]

    def describe(command: object, arguments: list[str]) -> None:
        path = "agentctl" + (" " + " ".join(arguments) if arguments else "")
        result = CliRunner().invoke(
            cli,
            [*arguments, "--help"],
            color=False,
            env={"TERM": "dumb", "NO_COLOR": "1", "COLUMNS": "88"},
        )
        if result.exit_code != 0:
            raise ValueError("CLI help generation failed")
        help_sections.extend([f"## {path}", "", "```text", result.stdout, "```", ""])
        if isinstance(command, TyperGroup):
            for name in sorted(command.commands):
                describe(command.commands[name], [*arguments, name])

    describe(command, [])
    files = {
        "openapi.json": json.dumps(create_app().openapi(), sort_keys=True, indent=2)
        + "\n",
        "cli.md": "\n".join(help_sections),
        "api.md": "# HTTP API reference\n\nRun the service and open `/docs` for interactive requests.\nDownload the offline {download}`OpenAPI schema <openapi.json>`.\nExecution needs explicitly selected external state. This single-operator API\nrequires an authorization perimeter before shared network exposure.\n",
        "index.md": "# Generated application reference\n\nBuilt offline from explicit capabilities, Pydantic schemas, FastAPI and Typer.\nCatalog entries describe capabilities; they do not enable or approve tools.\n\n```{toctree}\n:maxdepth: 1\n\ncapabilities\nresearch-flow\ncli\napi\n```\n",
    }
    for name, content in files.items():
        path = output / name
        if path.is_symlink():
            raise ValueError("reference files cannot be symlinks")
        path.write_text(content)
        paths.append(path)
    return paths
