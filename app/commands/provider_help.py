"""Render provider-specific local model catalogs in workflow and chat help."""

from typing import Any

import typer
import typer.core

from app.config.application import load_provider_catalog


def show_help_after_options(
    ctx: typer.Context, _param: typer.CallbackParam, value: bool
) -> bool:
    """Render command help after preceding options, including provider choice."""
    if value and not ctx.resilient_parsing:
        typer.echo(ctx.get_help())
        raise typer.Exit()
    return value


class ProviderAwareCommand(typer.core.TyperCommand):
    """Show configured model IDs after the user selects a provider in help."""

    def format_help(
        self,
        ctx: Any,
        formatter: Any,
    ) -> None:
        """Append the selected provider's locally configured models to help."""
        super().format_help(ctx, formatter)
        provider = ctx.params.get("provider")
        if provider is None:
            return
        models = load_provider_catalog().models_for(provider)
        with formatter.section(f"Models configured for {provider}"):
            formatter.write_dl(
                [(model, "") for model in models]
                or [
                    (
                        "No models configured",
                        "Set the matching SCAFFOLD_*_MODELS in .env",
                    )
                ]
            )
