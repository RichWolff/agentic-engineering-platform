"""Exercise a real Pydantic AI agent with a registered typed tool offline."""

import pytest
from pydantic import BaseModel
from pydantic_ai import Tool
from pydantic_ai.models.test import TestModel

from app.agents.factory import create_agent
from app.config.models import ModelSettings
from app.config.profiles import ModelProfile, ModelProfiles
from app.contracts.runtime import AgentSpec, CapabilityManifest
from app.runtime.errors import RuntimeFailure
from app.runtime.registry import ToolRegistry


class Request(BaseModel):
    """One deterministic tool request."""

    text: str


class Result(BaseModel):
    """Structured agent output."""

    answer: str


def test_agent_really_invokes_registered_tool_and_returns_typed_output() -> None:
    """The SDK tool path runs while no hosted model is contacted."""
    seen: list[str] = []

    def read_text(request: Request) -> Result:
        """Return a typed result and record the actual tool invocation."""
        seen.append(request.text)
        return Result(answer=request.text)

    registry: ToolRegistry[None] = ToolRegistry()
    tool = Tool(read_text, name="read_text")
    registry.register(
        CapabilityManifest(
            id="read_text",
            version="1.0.0",
            kind="tool",
            description="Read text",
            input_schema=Request.model_json_schema(),
            output_schema=Result.model_json_schema(),
            permissions=("text:read",),
            side_effect="read",
            docs_ref="reference/read-text",
        ),
        tool,
    )
    spec = AgentSpec(
        id="reader",
        version="1.0.0",
        model_profile="test",
        tool_ids=("read_text",),
        instructions="Read only supplied data.",
        permissions=("text:read",),
    )
    agent = create_agent(
        spec,
        model=TestModel(
            call_tools=["read_text"], custom_output_args={"answer": "done"}
        ),
        output_type=Result,
        deps_type=type(None),
        registry=registry,
    )
    result = agent.run_sync("Read this example")
    assert isinstance(result.output, Result)
    assert result.output.answer == "done"
    assert len(seen) == 1


def test_profile_ids_are_explicit_and_snapshots_exclude_secrets() -> None:
    """Profiles select existing provider settings without persisting credentials."""
    profiles = ModelProfiles(
        profiles={
            "chosen": ModelProfile(
                settings=ModelSettings.model_validate(
                    {
                        "provider": "openai",
                        "model": "test-model",
                        "api_key": "synthetic-secret",
                    }
                )
            )
        }
    )
    assert profiles.get("chosen").settings.model == "test-model"
    assert "synthetic-secret" not in profiles.model_dump_json()
    with pytest.raises(RuntimeFailure):
        profiles.get("missing")
