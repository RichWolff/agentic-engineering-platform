"""Inspect local persisted runs and explicitly recover stopped execution."""

import asyncio
import json
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

import typer

from app.commands.common import open_repository, safe_errors
from app.config.application import load_settings, load_state_settings
from app.workflows.research import create_research_service

cli = typer.Typer(
    no_args_is_help=True,
    help="Inspect checkpoints and manage explicitly selected local runs.",
)


@cli.command("inspect")
def inspect(
    run_id: UUID,
    state_root: Annotated[Path, typer.Option()],
    config: Annotated[Path | None, typer.Option()] = None,
) -> None:
    """Read one run without loading provider credentials or migrating state."""
    with safe_errors():
        repository = open_repository(state_root, load_state_settings(config))
        try:
            typer.echo(repository.get(run_id).model_dump_json(indent=2))
        finally:
            repository.close()


@cli.command("list")
def list_runs(
    state_root: Annotated[Path, typer.Option()],
    limit: Annotated[int, typer.Option(min=1, max=100)] = 20,
    config: Annotated[Path | None, typer.Option()] = None,
) -> None:
    """Print recent local run snapshots with a bounded count."""
    with safe_errors():
        repository = open_repository(state_root, load_state_settings(config))
        try:
            typer.echo(
                json.dumps(
                    [
                        item.model_dump(mode="json")
                        for item in repository.list(limit=limit)
                    ]
                )
            )
        finally:
            repository.close()


def execute_action(
    action: Literal["resume", "cancel"],
    run_id: UUID,
    state_root: Path,
    fixture: bool,
    config: Path | None = None,
) -> None:
    """Recompose the same service; recovery requires the prior worker to be stopped."""

    async def execute() -> None:
        service = create_research_service(
            state_root,
            fixture=fixture,
            settings=load_settings(config) if not fixture else None,
        )
        try:
            if action == "resume":
                typer.echo((await service.resume(run_id)).model_dump_json(indent=2))
            else:
                await service.cancel(run_id)
                typer.echo(service.repository.get(run_id).model_dump_json(indent=2))
        finally:
            await service.aclose()

    asyncio.run(execute())


@cli.command("resume")
def resume(
    run_id: UUID,
    state_root: Annotated[Path, typer.Option()],
    fixture: Annotated[bool, typer.Option()] = False,
    config: Annotated[Path | None, typer.Option()] = None,
) -> None:
    """Explicitly resume compatible checkpoints after stopping their old worker."""
    with safe_errors():
        execute_action("resume", run_id, state_root, fixture, config)


@cli.command("cancel")
def cancel(
    run_id: UUID,
    state_root: Annotated[Path, typer.Option()],
    fixture: Annotated[bool, typer.Option()] = False,
    config: Annotated[Path | None, typer.Option()] = None,
) -> None:
    """Cancel a queued run; another process's active worker must be stopped there."""
    with safe_errors():
        execute_action("cancel", run_id, state_root, fixture, config)
