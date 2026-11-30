"""Verify direct chat messages without model providers or workflow services."""

from collections.abc import Sequence
from pathlib import Path
from typing import cast

import pytest
from pydantic_ai import Agent, AgentRunResult
from pydantic_ai.messages import ModelMessage
from pydantic_ai.models.test import TestModel
from pydantic_ai.usage import UsageLimits
from typer.testing import CliRunner

from app.cli import cli

runner = CliRunner()


def test_chat_help_lists_models_for_selected_provider(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Direct chat help exposes the same selected model catalog as workflow help."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text("SCAFFOLD_ANTHROPIC_MODELS=claude-sonnet\n")
    result = runner.invoke(cli, ["chat", "--provider", "anthropic", "-h"])
    assert result.exit_code == 0, result.output
    assert "claude-sonnet" in result.output


def test_chat_command_sends_one_prompt_directly_to_selected_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One-shot chat returns the direct model answer without a research run."""
    from app.commands import chat as chat_command

    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text("SCAFFOLD_OLLAMA_MODELS=qwen3\n")
    monkeypatch.setattr(
        chat_command,
        "build_model",
        lambda _settings: TestModel(custom_output_text="A direct answer."),
    )

    result = runner.invoke(
        cli,
        ["chat", "--provider", "ollama", "--model", "qwen3", "Hello there"],
    )

    assert result.exit_code == 0, result.output
    assert "A direct answer." in result.output
    assert not (tmp_path / "state").exists()


def test_interactive_chat_keeps_turn_history_in_memory() -> None:
    """An interactive session answers several turns and exits on its command."""
    from app.commands.chat import run_chat_session

    agent: Agent[None, str] = Agent(TestModel(custom_output_text="offline reply"))
    history_sizes: list[int] = []

    class RecordingAgent:
        async def run(
            self,
            prompt: str,
            *,
            message_history: Sequence[ModelMessage] | None,
            usage_limits: UsageLimits,
        ) -> AgentRunResult[str]:
            history_sizes.append(len(message_history or []))
            return await agent.run(
                prompt,
                message_history=message_history,
                usage_limits=usage_limits,
            )

    recording_agent = cast(Agent[None, str], RecordingAgent())
    input_lines = iter(["first question", "follow-up question", "/exit"])
    displayed: list[str] = []

    async def run() -> None:
        await run_chat_session(
            recording_agent,
            None,
            read_line=lambda _prompt: next(input_lines),
            write_line=displayed.append,
        )

    import asyncio

    asyncio.run(run())
    assert displayed == ["Assistant: offline reply", "Assistant: offline reply"]
    assert history_sizes == [0, 2]
