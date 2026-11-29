"""Discover MCP metadata separately from explicit operator approval and invocation."""

import asyncio
import json
from pathlib import Path
import sys
from typing import Annotated

import typer
from pydantic import JsonValue, TypeAdapter

from app.commands.common import safe_errors
from app.integrations.mcp.client import MCPClient
from app.integrations.mcp.contracts import AdminCommand, MCPServerConfig

cli = typer.Typer(
    no_args_is_help=True,
    help="Validate configuration, discover schemas, and test explicitly approved MCP tools.",
)


def bounded_file(path: Path) -> str:
    """Bound operator configuration before parsing it; files must be explicitly named."""
    if path.stat().st_size > 128 * 1024:
        raise ValueError("file exceeds configuration budget")
    return path.read_text()


def client_for(
    config: Path, allow_host: list[str], approvals: Path | None = None
) -> MCPClient:
    """Fixed admin profiles are source code, never executable command arguments."""
    approved = (
        TypeAdapter(dict[str, str]).validate_json(bounded_file(approvals))
        if approvals
        else {}
    )
    return MCPClient(
        MCPServerConfig.model_validate_json(bounded_file(config)),
        command_profiles={
            "synthetic": AdminCommand(
                Path(sys.executable), ("-m", "app.integrations.mcp.synthetic_server")
            )
        },
        approved_tools=approved,
        allowed_http_hosts=frozenset(allow_host),
    )


@cli.command("validate")
def validate(config: Path) -> None:
    """Validate nonsecret server config offline; disabled remains disabled."""
    with safe_errors():
        selected = MCPServerConfig.model_validate_json(bounded_file(config))
        typer.echo(
            json.dumps(
                {"status": "valid", "id": selected.id, "enabled": selected.enabled}
            )
        )


@cli.command("discover")
def discover(
    config: Path, allow_host: Annotated[list[str] | None, typer.Option()] = None
) -> None:
    """List untrusted tool schemas/hashes without approving or invoking them."""
    with safe_errors():

        async def execute() -> None:
            async with client_for(config, allow_host or []) as client:
                typer.echo(
                    json.dumps(
                        [
                            item.model_dump(mode="json")
                            for item in await client.discover()
                        ]
                    )
                )

        asyncio.run(execute())


@cli.command("test")
def test(
    config: Path,
    tool_id: str,
    arguments: Annotated[Path, typer.Option()],
    approvals: Annotated[Path | None, typer.Option()] = None,
    allow_host: Annotated[list[str] | None, typer.Option()] = None,
) -> None:
    """Call one pinned approved tool; discovery alone never permits execution."""
    with safe_errors():
        data = TypeAdapter(dict[str, JsonValue]).validate_json(bounded_file(arguments))

        async def execute() -> None:
            async with client_for(config, allow_host or [], approvals) as client:
                await client.discover()
                typer.echo((await client.call(tool_id, data)).model_dump_json(indent=2))

        asyncio.run(execute())
