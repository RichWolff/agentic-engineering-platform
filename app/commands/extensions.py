"""Expose explicit source generation and offline reference/capability inspection."""

import json
from pathlib import Path
from typing import Annotated, Literal

import typer

from app.catalog import build_catalog
from app.commands.common import safe_errors
from app.documentation import generate_documentation
from app.generators import ComponentKind, generate_component, generate_mcp_config

scaffold = typer.Typer(
    no_args_is_help=True,
    help="Generate working source, tests and docs; refuse overwrites.",
)
docs = typer.Typer(
    no_args_is_help=True, help="Generate application references offline."
)
listing = typer.Typer(
    no_args_is_help=True,
    help="Inspect explicit built-in capability metadata; not approval.",
)


def create_component(kind: ComponentKind, name: str, root: Path) -> None:
    """Use the shared source generator; CLI dashes become Python underscores."""
    with safe_errors():
        typer.echo(
            json.dumps(
                [
                    str(path)
                    for path in generate_component(root, kind, name.replace("-", "_"))
                ]
            )
        )


for _kind in ("tool", "skill", "workflow", "agent", "integration"):

    def register(kind: ComponentKind) -> None:
        """Bind one typed component kind without dynamic imports or evaluation."""

        @scaffold.command(kind)
        def generate(
            name: str, root: Annotated[Path, typer.Option()] = Path(".")
        ) -> None:
            """Create a typed working example with a test and documentation."""
            create_component(kind, name, root)

    register(_kind)  # validated fixed source identifiers, never request code


@scaffold.command("mcp")
def mcp(name: str, root: Annotated[Path, typer.Option()] = Path(".")) -> None:
    """Write disabled config referencing the fixed synthetic admin profile."""
    with safe_errors():
        typer.echo(json.dumps([str(path) for path in generate_mcp_config(root, name)]))


@docs.command("generate")
def generate_docs(
    output: Annotated[Path, typer.Option()] = Path("docs/generated"),
) -> None:
    """Build deterministic catalogs, JSON Schemas, API, CLI and flow docs."""
    with safe_errors():
        typer.echo(json.dumps([str(path) for path in generate_documentation(output)]))


def list_kind(
    kind: Literal["tool", "skill", "workflow", "agent", "integration"],
) -> None:
    """Print manifests for one fixed entity kind without enabling a capability."""
    typer.echo(
        json.dumps(
            [
                item.model_dump(mode="json")
                for item in build_catalog().list()
                if item.kind == kind
            ]
        )
    )


for _entity in ("tool", "skill", "workflow", "agent", "integration"):

    def register_list(
        kind: Literal["tool", "skill", "workflow", "agent", "integration"],
    ) -> None:
        """Bind plural listing commands explicitly in the CLI composition root."""

        @listing.command(kind + "s")
        def show() -> None:
            """List versioned manifests with schemas, permissions and side effects."""
            list_kind(kind)

    register_list(_entity)
