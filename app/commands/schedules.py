"""Tick explicitly enabled schedules without installing a background scheduler."""

import asyncio
from pathlib import Path
from typing import Annotated

import typer

from app.commands.common import safe_errors
from app.commands.mcp import bounded_file
from app.config.application import load_settings
from app.contracts.schedules import ScheduleSpec
from app.workflows.research import create_research_service
from app.workflows.schedules import tick

cli = typer.Typer(
    no_args_is_help=True,
    help="Execute one explicitly enabled schedule bucket; no daemon.",
)


@cli.command("tick")
def run_tick(
    schedule: Path,
    state_root: Annotated[Path, typer.Option()],
    fixture: Annotated[bool, typer.Option()] = False,
    config: Annotated[Path | None, typer.Option()] = None,
) -> None:
    """Persist one idempotent periodic result and source-hash comparison."""
    with safe_errors():
        spec = ScheduleSpec.model_validate_json(bounded_file(schedule))

        async def execute() -> None:
            service = create_research_service(
                state_root,
                fixture=fixture,
                settings=load_settings(config) if not fixture else None,
            )
            try:
                typer.echo((await tick(spec, service)).model_dump_json(indent=2))
            finally:
                await service.aclose()

        asyncio.run(execute())
