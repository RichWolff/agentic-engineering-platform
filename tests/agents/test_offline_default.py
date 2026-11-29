"""Prove tests cannot make paid model requests even if a provider is constructed."""

import asyncio

import httpx
import httpx2
import pytest
from openai import AsyncOpenAI
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider


def test_real_provider_request_is_denied_before_http(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A real SDK model is blocked at the framework boundary, not just mocked IO."""
    attempts: list[str] = []

    async def forbidden_http(*args: object, **kwargs: object) -> None:
        attempts.append("attempt")
        raise AssertionError("outbound HTTP must never be attempted")

    monkeypatch.setattr(httpx.AsyncClient, "send", forbidden_http)
    monkeypatch.setattr(httpx2.AsyncClient, "send", forbidden_http)

    async def run() -> None:
        async with AsyncOpenAI(api_key="synthetic-test-key", max_retries=0) as client:
            model = OpenAIChatModel(
                "test-model", provider=OpenAIProvider(openai_client=client)
            )
            with pytest.raises(RuntimeError, match="Model requests are not allowed"):
                await Agent(model).run("test")

    asyncio.run(run())
    assert attempts == []
