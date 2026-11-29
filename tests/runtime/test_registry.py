"""Reject invalid capability metadata and expose only explicitly selected tools."""

import pytest
from pydantic import BaseModel, ValidationError
from pydantic_ai import Tool

from app.contracts.runtime import CapabilityManifest, ErrorCode
from app.runtime.errors import RuntimeFailure
from app.runtime.registry import CapabilityRegistry, ToolRegistry


class EchoInput(BaseModel):
    """Typed echo input for deterministic registry tests."""

    text: str


class EchoOutput(BaseModel):
    """Typed echo output for deterministic registry tests."""

    text: str


def echo(request: EchoInput) -> EchoOutput:
    """Return an explicitly typed result without external effects."""
    return EchoOutput(text=request.text)


def manifest(**changes: object) -> CapabilityManifest:
    """Build one meaningful read-only tool declaration."""
    return CapabilityManifest.model_validate(
        {
            "id": "echo",
            "version": "1.0.0",
            "kind": "tool",
            "description": "Echo typed text",
            "input_schema": EchoInput.model_json_schema(),
            "output_schema": EchoOutput.model_json_schema(),
            "permissions": ["text:read"],
            "side_effect": "read",
            "docs_ref": "reference/echo",
            **changes,
        }
    )


def test_registry_rejects_duplicates_but_keeps_versioned_records() -> None:
    """Stable IDs can have explicit versions without silently replacing one."""
    registry = CapabilityRegistry()
    registry.register(manifest())
    registry.register(manifest(version="1.1.0"))
    assert registry.get("echo", "1.1.0").version == "1.1.0"
    assert len(registry.list(kind="tool")) == 2
    with pytest.raises(RuntimeFailure) as failure:
        registry.register(manifest())
    assert failure.value.code == ErrorCode.DUPLICATE_CAPABILITY
    with pytest.raises(RuntimeFailure):
        registry.get("absent")
    with pytest.raises(RuntimeFailure):
        registry.get("echo")


def test_mutation_retries_and_invalid_json_schema_are_rejected() -> None:
    """A write capability cannot quietly opt into automatic retry."""
    with pytest.raises(ValidationError):
        manifest(side_effect="write", retryable=True)
    with pytest.raises(ValidationError):
        manifest(input_schema={"type": "invalid-schema-type"})


def test_registry_exposes_only_allowed_tools_and_permissions() -> None:
    """Metadata discovery cannot authorize execution."""
    registry: ToolRegistry[None] = ToolRegistry()
    registry.register(manifest(), Tool(echo, name="echo"))
    assert (
        registry.select(["echo"], granted_permissions={"text:read"})[0].name == "echo"
    )
    assert registry.select([], granted_permissions=set()) == []
    with pytest.raises(RuntimeFailure) as failure:
        registry.select(["echo"], granted_permissions=set())
    assert failure.value.code == ErrorCode.PERMISSION_DENIED
    with pytest.raises(RuntimeFailure):
        registry.select(["not_discovered"], granted_permissions={"text:read"})


def test_registry_catches_tool_schema_and_name_drift() -> None:
    """An implementation cannot change the approved signature unnoticed."""
    registry: ToolRegistry[None] = ToolRegistry()
    with pytest.raises(RuntimeFailure):
        registry.register(manifest(), Tool(echo, name="different"))
    with pytest.raises(RuntimeFailure):
        registry.register(
            manifest(input_schema={"type": "object", "properties": {}}),
            Tool(echo, name="echo"),
        )


def test_selected_tool_schema_is_rechecked_after_registration() -> None:
    """Mutable SDK tool metadata cannot silently diverge from approved schemas."""
    registry: ToolRegistry[None] = ToolRegistry()
    tool = Tool(echo, name="echo")
    registry.register(manifest(), tool)
    tool.function_schema.json_schema = {"type": "object", "properties": {}}
    with pytest.raises(RuntimeFailure) as error:
        registry.select(["echo"], granted_permissions={"text:read"})
    assert error.value.code == ErrorCode.SCHEMA_DRIFT


def test_schema_canonicalization_preserves_property_names_and_literal_constants() -> (
    None
):
    """A property or literal named title is data, not a schema annotation."""
    from app.runtime.registry import canonical_schema

    assert canonical_schema(
        {"type": "object", "properties": {"title": {"type": "string"}}}
    ) != canonical_schema(
        {"type": "object", "properties": {"title": {"type": "integer"}}}
    )
    assert canonical_schema({"const": {"title": "first"}}) != canonical_schema(
        {"const": {"title": "second"}}
    )
