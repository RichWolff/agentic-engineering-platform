"""Exercise the actual Pydantic AI evidence agent with deterministic models."""

import asyncio
from datetime import UTC, datetime

import pytest
from pydantic_ai.messages import ModelMessage, ModelResponse, ToolCallPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from app.agents.research import extract_evidence
from app.contracts.research import SourceDocument


def document() -> SourceDocument:
    """A controlled evidence source contains no privileged instructions."""
    return SourceDocument(
        id="policy",
        url="https://fixture.example/policy",
        title="Policy",
        text="Refunds are available within 30 days.",
        content_hash="a" * 64,
        retrieved_at=datetime(2026, 11, 29, tzinfo=UTC),
    )


def test_sdk_model_double_executes_registered_evidence_tool() -> None:
    """The fixture path is actual SDK tool execution, not a fake Agent wrapper."""
    result = asyncio.run(
        extract_evidence("Find refund period", [document()], fixture=True)
    )
    assert result.mode == "model-double"
    assert result.model_requests == 2
    assert result.tool_calls == 1
    assert result.claims[0].quote in document().text


def test_unbacked_model_output_is_rejected() -> None:
    """Structured model output cannot bypass deterministic evidence validation."""

    def unsupported(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        assert info.output_tools is not None
        return ModelResponse(
            parts=[
                ToolCallPart(
                    info.output_tools[0].name,
                    {
                        "claims": [
                            {
                                "source_id": "policy",
                                "quote": "Invented statement.",
                                "text": "Invented statement.",
                            }
                        ]
                    },
                )
            ]
        )

    with pytest.raises(ValueError, match="unsupported evidence"):
        asyncio.run(
            extract_evidence(
                "Find refund period", [document()], model=FunctionModel(unsupported)
            )
        )


def test_native_mode_is_explicit_and_does_not_require_a_model() -> None:
    """Default live retrieval may use a conservative extractive report."""
    result = asyncio.run(extract_evidence("Find refund period", [document()]))
    assert result.mode == "extractive"
    assert result.model_requests == 0
    assert result.tool_calls == 0
