"""Offline reference generation exposes real contracts without opening clients."""

import json
from pathlib import Path
from unittest.mock import patch

from jsonschema import Draft202012Validator
import pytest

from app.catalog import build_catalog, generate_reference
from app.contracts.research import (
    CrawlInput,
    CrawlResult,
    EvidenceVerificationInput,
    VerifiedEvidence,
)


def test_catalog_contains_versioned_typed_capabilities_without_io() -> None:
    """Building metadata must not discover MCP or instantiate providers/web clients."""
    with (
        patch("socket.socket", side_effect=AssertionError("network forbidden")),
        patch("subprocess.Popen", side_effect=AssertionError("process forbidden")),
    ):
        registry = build_catalog()
    required = {
        "research.plan",
        "research.crawl",
        "research.collect",
        "research.extract",
        "research.verify",
        "research.report",
        "website.research",
        "web.fetch",
        "artifact.save",
        "synthetic.platform",
        "synthetic.data",
        "synthetic.events",
    }
    assert required <= {item.id for item in registry.list()}
    for item in registry.list():
        assert item.version == "1.0.0"
        assert item.input_schema and item.output_schema and item.docs_ref
        assert item.timeout_seconds > 0
    assert registry.get("web.fetch").permissions == ("web.read",)
    assert registry.get("artifact.save").side_effect == "write"
    assert registry.get("research.crawl").input_schema == CrawlInput.model_json_schema()
    assert (
        registry.get("research.crawl").output_schema == CrawlResult.model_json_schema()
    )
    assert (
        registry.get("research.verify").input_schema
        == EvidenceVerificationInput.model_json_schema()
    )
    assert (
        registry.get("research.verify").output_schema
        == VerifiedEvidence.model_json_schema()
    )
    assert registry.get("research.collect").input_schema == {
        "additionalProperties": False,
        "type": "object",
        "properties": {},
    }


def test_reference_is_deterministic_and_matches_catalog(tmp_path: Path) -> None:
    """JSON schemas, capability docs and a readable workflow graph are generated offline."""
    first = tmp_path / "first"
    second = tmp_path / "second"
    paths = generate_reference(first)
    generate_reference(second)
    assert paths
    for path in paths:
        assert path.read_bytes() == (second / path.relative_to(first)).read_bytes()
    catalog = json.loads((first / "capabilities.json").read_text(encoding="utf-8"))
    assert len(catalog) == len(build_catalog().list())
    for manifest in build_catalog().list():
        schema = json.loads(
            (first / "schemas" / f"{manifest.id}.input.json").read_text(
                encoding="utf-8"
            )
        )
        assert schema == manifest.input_schema
    page = (first / "capabilities.md").read_text(encoding="utf-8")
    assert "research.collect" in page and "evidence.read" in page
    assert "subgraph" in (first / "research-flow.md").read_text(encoding="utf-8")


def test_reference_refuses_symlink_output_and_schema_directory(tmp_path: Path) -> None:
    """Disposable documentation writes do not follow existing symlink targets."""
    outside = tmp_path / "outside"
    outside.mkdir()
    alias = tmp_path / "alias"
    alias.symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError):
        generate_reference(alias)
    output = tmp_path / "output"
    output.mkdir()
    (output / "schemas").symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError):
        generate_reference(output)
    assert list(outside.iterdir()) == []
    assert not (output / "capabilities.json").exists()


def test_each_capability_has_valid_examples_and_task_handoff_guidance(
    tmp_path: Path,
) -> None:
    """Every documented boundary has schema-valid examples and usable engineering guidance."""
    generate_reference(tmp_path)
    page = (tmp_path / "capabilities.md").read_text(encoding="utf-8")
    for manifest in build_catalog().list():
        request = json.loads(
            (tmp_path / "examples" / f"{manifest.id}.request.json").read_text(
                encoding="utf-8"
            )
        )
        response = json.loads(
            (tmp_path / "examples" / f"{manifest.id}.response.json").read_text(
                encoding="utf-8"
            )
        )
        Draft202012Validator(manifest.input_schema).validate(request)
        Draft202012Validator(manifest.output_schema).validate(response)
        section = page.split(f"### {manifest.id}\n", 1)[1].split("\n### ", 1)[0]
        assert "Source:" in section
        assert "Consumers:" in section
        assert "Failures:" in section
        assert "Example request" in section
        assert "Example response" in section


def test_catalog_discloses_report_and_workflow_artifact_writes() -> None:
    """Documentation cannot classify artifact-producing operations as read-only."""
    registry = build_catalog()
    for name in ["research.report", "website.research"]:
        manifest = registry.get(name)
        assert manifest.side_effect == "write"
        assert "artifact.write" in manifest.permissions


def test_catalog_describes_explicit_schedule_contract() -> None:
    """An implemented scheduled tick appears with its actual validated boundaries."""
    from app.contracts.schedules import ScheduleSpec, ScheduleResult

    manifest = build_catalog().get("schedule.tick")
    assert manifest.input_schema == ScheduleSpec.model_json_schema()
    assert manifest.output_schema == ScheduleResult.model_json_schema()
    assert manifest.side_effect == "write"
