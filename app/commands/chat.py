"""Send one-off or interactive messages directly to a selected model."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from typing import Annotated

from pydantic_ai import Agent
from pydantic_ai.messages import ModelMessage
from pydantic_ai.usage import UsageLimits
import typer

from app.commands.common import safe_errors
from app.config.application import load_provider_catalog
from app.config.models import build_model
from app.config.provider_catalog import ProviderName
from app.commands.provider_help import show_help_after_options


async def run_chat_session(
    agent: Agent[None, str],
    initial_prompt: str | None,
    *,
    read_line: Callable[[str], str] = input,
    write_line: Callable[[str], object] = print,
) -> None:
    """Run direct model turns, retaining message history only in this process."""
    history: list[ModelMessage] = []

    async def send(prompt: str) -> None:
        result = await agent.run(
            prompt,
            message_history=history,
            usage_limits=UsageLimits(request_limit=1, total_tokens_limit=8192),
        )
        history.extend(result.new_messages())
        write_line(f"Assistant: {result.output}")

    if initial_prompt is not None:
        if initial_prompt.strip():
            await send(initial_prompt.strip())
        return

    while True:
        try:
            prompt = read_line("You: ").strip()
        except EOFError:
            return
        if prompt.lower() in {"/exit", "/quit"}:
            return
        if prompt:
            await send(prompt)


def chat(
    provider: Annotated[
        ProviderName | None,
        typer.Option(help="Provider whose configured model to use."),
    ] = None,
    model: Annotated[
        str | None,
        typer.Option(help="Model ID listed for --provider in .env."),
    ] = None,
    prompt: Annotated[
        str | None,
        typer.Argument(help="Optional one-shot prompt; omit for interactive chat."),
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
    """Chat directly with a configured model without a workflow or tools."""
    with safe_errors():
        if provider is None or model is None:
            raise ValueError("select both --provider and --model")
        settings = load_provider_catalog().select(provider, model)
        agent: Agent[None, str] = Agent(
            model=build_model(settings),
            instructions="Respond directly and helpfully to the user's message.",
            retries=0,
        )

        async def interact() -> None:
            try:
                await run_chat_session(agent, prompt)
            except Exception:
                typer.echo('{"error":{"code":"model_request_failed"}}', err=True)
                raise typer.Exit(1) from None

        asyncio.run(interact())
