"""Operate and extend the agent application through explicit local commands."""

import json
from pathlib import Path
import sys

import typer

from app.config.runtime import AppSettings
from app.scaffold import initialize_project

cli = typer.Typer(
    no_args_is_help=True, help="Start, inspect, and extend your agent application."
)


@cli.command()
def doctor() -> None:
    """Validate local configuration without contacting a model or exposing secrets."""
    try:
        settings = AppSettings()
    except ValueError:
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


if __name__ == "__main__":
    cli()
