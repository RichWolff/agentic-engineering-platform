"""Run the bounded reference workflow using explicit fixture/live selections."""

import asyncio
from pathlib import Path
from typing import Annotated

import typer

from app.commands.common import safe_errors
from app.commands.provider_help import ProviderAwareCommand, show_help_after_options
from app.config.application import load_provider_catalog, load_settings
from app.config.provider_catalog import ProviderName
from app.contracts.research import ResearchRequest
from app.skills.research import plan_research
from app.workflows.research import create_research_service

cli = typer.Typer(
    no_args_is_help=True, help="Validate or execute the reference research workflow."
)


@cli.command("run", cls=ProviderAwareCommand, add_help_option=False)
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
    provider: Annotated[
        ProviderName | None,
        typer.Option(help="Provider whose configured model to use."),
    ] = None,
    model: Annotated[
        str | None,
        typer.Option(help="Model ID listed for --provider in .env."),
    ] = None,
    help: Annotated[
        bool,
        typer.Option(
            "--help",
            "-h",
            is_eager=False,
            callback=show_help_after_options,
            help="Show this message and exit.",
        ),
    ] = False,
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
            has_cli_selection = provider is not None or model is not None
            settings = None
            if has_cli_selection:
                if fixture:
                    raise ValueError(
                        "provider/model selection cannot be used with fixture mode"
                    )
                if provider is None or model is None:
                    raise ValueError("select both --provider and --model")
                selected = load_provider_catalog().select(provider, model)
                settings = load_settings(
                    config,
                    validate_model=False,
                    model_override=selected,
                ).model_copy(update={"research_profile": None})
            elif not fixture:
                settings = load_settings(config)
            service = create_research_service(
                state_root,
                fixture=fixture,
                settings=settings,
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
