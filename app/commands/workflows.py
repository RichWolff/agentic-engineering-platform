"""Run the bounded reference workflow using explicit fixture/live selections."""

import asyncio
from pathlib import Path
from typing import Annotated

import typer

from app.commands.common import safe_errors
from app.config.application import load_settings
from app.contracts.research import ResearchRequest
from app.skills.research import plan_research
from app.workflows.research import create_research_service

cli = typer.Typer(
    no_args_is_help=True, help="Validate or execute the reference research workflow."
)


@cli.command("run")
def run(
    state_root: Annotated[Path, typer.Option(help="Absolute external storage root.")],
    seed: Annotated[
        list[str],
        typer.Option(help="Explicit public seed URL; repeat for multiple seeds."),
    ],
    objective: Annotated[str, typer.Option()],
    fixture: Annotated[
        bool, typer.Option(help="Use bundled data and SDK TestModel; no network.")
    ] = False,
    use_model: Annotated[
        bool, typer.Option(help="Opt into the explicitly configured live model.")
    ] = False,
    max_pages: Annotated[int, typer.Option(min=1, max=20)] = 5,
    max_depth: Annotated[int, typer.Option(min=0, max=3)] = 1,
    idempotency_key: Annotated[str | None, typer.Option()] = None,
    config: Annotated[
        Path | None,
        typer.Option(help="Optional nonsecret TOML model/MCP configuration."),
    ] = None,
) -> None:
    """Produce cited JSON plus external source/report artifacts and checkpoints."""
    with safe_errors():
        request = ResearchRequest.model_validate(
            {
                "seed_urls": seed,
                "objective": objective,
                "max_pages": max_pages,
                "max_depth": max_depth,
                "use_model": use_model,
            }
        )

        async def execute() -> None:
            service = create_research_service(
                state_root,
                fixture=fixture,
                settings=load_settings(config) if not fixture else None,
            )
            try:
                report = await service.run(request, idempotency_key=idempotency_key)
                typer.echo(report.model_dump_json(indent=2))
            finally:
                await service.aclose()

        asyncio.run(execute())


@cli.command("validate")
def validate(request: Path) -> None:
    """Validate a JSON request and print its bounded native research plan."""
    with safe_errors():
        from app.tools.web import validate_url

        data = ResearchRequest.model_validate_json(request.read_text())
        for url in data.seed_urls:
            validate_url(str(url), data.allowed_domains)
        typer.echo(__import__("json").dumps(plan_research(data)))
