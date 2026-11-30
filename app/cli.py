"""Operate and extend the agent application through explicit local commands."""

import json
from pathlib import Path
import sys

import typer

from app.config.application import load_settings, load_state_settings
from app.commands.common import open_repository, safe_errors
from app.commands.chat import chat as chat_command
from app.commands.provider_help import ProviderAwareCommand
from app.commands.workflows import cli as workflows
from app.commands.runs import cli as runs
from app.commands.mcp import cli as mcp
from app.commands.schedules import cli as schedules
from app.commands.extensions import docs, listing, scaffold
from app.contracts.research import (
    DocumentAnalysisInput,
    SnapshotComparisonInput,
    Extraction,
)
from app.skills.research import analyze_documents, compare_snapshots
from app.scaffold import initialize_project
from app.runtime.errors import RuntimeFailure

cli = typer.Typer(
    no_args_is_help=True, help="Start, inspect, and extend your agent application."
)


cli.command("chat", cls=ProviderAwareCommand, add_help_option=False)(chat_command)
cli.add_typer(workflows, name="workflow")
cli.add_typer(runs, name="runs")
cli.add_typer(mcp, name="mcp")
cli.add_typer(schedules, name="schedule")
cli.add_typer(docs, name="docs")
cli.add_typer(listing, name="list")
cli.add_typer(scaffold, name="scaffold")


@cli.command()
def doctor(
    state_root: Path | None = typer.Option(None),
    config: Path | None = typer.Option(None),
) -> None:
    """Validate local configuration without contacting a model or exposing secrets."""
    try:
        settings = load_settings(config)
    except ValueError, OSError, RuntimeFailure:
        typer.echo(json.dumps({"status": "invalid_configuration"}))
        raise typer.Exit(2) from None
    typer.echo(
        json.dumps(
            {
                "status": "ok",
                "python": f"{sys.version_info.major}.{sys.version_info.minor}",
                "model_configured": settings.model.provider is not None,
                "history_enabled": settings.history.enabled,
                "artifacts_enabled": settings.artifacts.enabled,
                "state_ready": state_ready(state_root, config),
            }
        )
    )


@cli.command("init")
def initialize(
    destination: Path,
    name: str = typer.Option(..., "--name"),
    template: Path = typer.Option(Path("."), "--template"),
) -> None:
    """Create a new owned source project; refuse to overwrite existing files."""
    try:
        project = initialize_project(template, destination, name)
    except ValueError, OSError:
        typer.echo(
            "Project could not be initialized; check name, source and destination.",
            err=True,
        )
        raise typer.Exit(2) from None
    typer.echo(str(project))


def state_ready(root: Path | None, config: Path | None = None) -> bool | None:
    """Inspect a deliberately selected location without creating a database."""
    if root is None:
        return None
    with safe_errors():
        repository = open_repository(root, load_settings(config).state)
        try:
            return repository.is_ready()
        finally:
            repository.close()
    return False


@cli.command()
def migrate(
    state_root: Path = typer.Option(...), config: Path | None = typer.Option(None)
) -> None:
    """Apply packaged schema upgrades to explicitly selected external local state."""
    with safe_errors():
        repository = open_repository(state_root, load_state_settings(config))
        try:
            repository.migrate()
            typer.echo(json.dumps({"revision": repository.current_revision()}))
        finally:
            repository.close()


@cli.command()
def analyze(document: Path) -> None:
    """Extract cited quotes from supplied normalized documents without networking."""
    with safe_errors():
        data = DocumentAnalysisInput.model_validate_json(document.read_text())
        typer.echo(
            Extraction(
                claims=analyze_documents(data.objective, data.documents)
            ).model_dump_json(indent=2)
        )


@cli.command()
def compare(document: Path) -> None:
    """Compare supplied source snapshots using the shared hash-comparison skill."""
    with safe_errors():
        data = SnapshotComparisonInput.model_validate_json(document.read_text())
        typer.echo(
            compare_snapshots(data.previous, data.current).model_dump_json(indent=2)
        )


if __name__ == "__main__":
    cli()
