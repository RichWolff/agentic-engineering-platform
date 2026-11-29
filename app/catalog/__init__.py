"""Generate deterministic capability/schema/flow references without external I/O."""

import json
from pathlib import Path

from pydantic import JsonValue

from app.agents.research import EvidenceResult, evidence_registry
from app.catalog.contracts import (
    ArtifactSaveInput,
    FetchInput,
    ReportInput,
    ResearchPlan,
)
from app.catalog.examples import reference_examples
from app.contracts.artifacts import ArtifactRef
from app.contracts.research import (
    DocumentAnalysisInput,
    CrawlInput,
    CrawlResult,
    EvidenceVerificationInput,
    ResearchReport,
    ResearchRequest,
    VerifiedEvidence,
)
from app.contracts.runtime import CapabilityManifest
from app.contracts.schedules import ScheduleSpec, ScheduleResult
from app.integrations.contracts import IntegrationHealth, IntegrationMetadata
from app.integrations.synthetic import InProcessEvents, SyntheticData, SyntheticPlatform
from app.runtime.registry import CapabilityRegistry
from app.tools.web import FetchedPage


def build_catalog() -> CapabilityRegistry:
    """Describe built-ins offline; metadata is neither approval nor registration.

    research.collect is the actual registered SDK tool. The other research IDs
    describe native skills and logical workflow phases. Adapter metadata describes
    extension ports; it never implies a universal integration execute operation.
    No model is created and no tool, connector, process or network session starts.
    """
    registry = CapabilityRegistry()

    def add(
        identifier: str,
        kind: str,
        description: str,
        input_schema: dict[str, JsonValue],
        output_schema: dict[str, JsonValue],
        permissions: tuple[str, ...] = (),
        side_effect: str = "none",
    ) -> None:
        registry.register(
            CapabilityManifest.model_validate(
                {
                    "id": identifier,
                    "version": "1.0.0",
                    "kind": kind,
                    "description": description,
                    "input_schema": input_schema,
                    "output_schema": output_schema,
                    "permissions": permissions,
                    "side_effect": side_effect,
                    "timeout_seconds": 30,
                    "docs_ref": (
                        "docs/application/quickstart.md"
                        if identifier.startswith(("research.", "website."))
                        else "docs/generated/capabilities.md"
                    ),
                }
            )
        )

    add(
        "research.plan",
        "skill",
        "Native fixed traversal plan; no retrieval.",
        ResearchRequest.model_json_schema(),
        ResearchPlan.model_json_schema(),
    )
    add(
        "research.crawl",
        "skill",
        "Workflow-owned bounded public-source retrieval phase.",
        CrawlInput.model_json_schema(),
        CrawlResult.model_json_schema(),
        ("web.read",),
        "read",
    )
    for manifest in evidence_registry().capabilities.list():
        registry.register(manifest)
    add(
        "research.extract",
        "agent",
        "Native lexical extraction or explicitly injected bounded SDK agent; no implicit model.",
        DocumentAnalysisInput.model_json_schema(),
        EvidenceResult.model_json_schema(),
        ("evidence.read",),
        "read",
    )
    add(
        "research.verify",
        "skill",
        "Native exact-quote verification against supplied snapshots.",
        EvidenceVerificationInput.model_json_schema(),
        VerifiedEvidence.model_json_schema(),
    )
    add(
        "research.report",
        "skill",
        "Workflow-owned typed report assembly phase; not a model-visible tool.",
        ReportInput.model_json_schema(),
        ResearchReport.model_json_schema(),
        ("artifact.write",),
        "write",
    )
    add(
        "website.research",
        "workflow",
        "Compose scoped retrieval, evidence validation and a required external report artifact.",
        ResearchRequest.model_json_schema(),
        ResearchReport.model_json_schema(),
        ("web.read", "artifact.write", "state.write"),
        "write",
    )
    add(
        "schedule.tick",
        "workflow",
        "Explicit enabled interval bucket with persisted research and source-hash comparison; no daemon.",
        ScheduleSpec.model_json_schema(),
        ScheduleResult.model_json_schema(),
        ("web.read", "artifact.write", "state.write"),
        "write",
    )
    add(
        "web.fetch",
        "tool",
        "Native public fetcher under separately composed URL, DNS, robots and byte policy.",
        FetchInput.model_json_schema(),
        FetchedPage.model_json_schema(),
        ("web.read",),
        "read",
    )
    artifact_schema: dict[str, JsonValue] = {
        "anyOf": [ArtifactRef.model_json_schema(), {"type": "null"}]
    }
    add(
        "artifact.save",
        "tool",
        "Opt-in sanitized text storage under a user-selected external root; disabled returns null.",
        ArtifactSaveInput.model_json_schema(),
        artifact_schema,
        ("artifact.write",),
        "write",
    )
    for adapter in (SyntheticPlatform(), SyntheticData(), InProcessEvents()):
        add(
            adapter.metadata.id,
            "integration",
            "Disabled synthetic adapter metadata and lifecycle health; no real domain connector.",
            IntegrationMetadata.model_json_schema(),
            IntegrationHealth.model_json_schema(),
            tuple(sorted(adapter.metadata.permissions)),
            "read",
        )
    return registry


def generate_reference(output: Path) -> list[Path]:
    """Write reproducible derived docs under an explicitly chosen build directory.

    This output is disposable and overwritten deterministically, unlike component
    source generation. Choose a trusted build path. No timestamps, environment
    values, credentials, live discovery or model requests enter these artifacts.
    """
    if output.is_symlink():
        raise ValueError("reference output cannot be a symlink")
    output.mkdir(parents=True, exist_ok=True)
    manifests = build_catalog().list()
    examples = reference_examples()
    files: dict[Path, str] = {}

    def serialized(value: object) -> str:
        return json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n"

    files[Path("capabilities.json")] = serialized(
        [item.model_dump(mode="json") for item in manifests]
    )
    rows = [
        "# Capability reference",
        "",
        "Generated offline from explicit built-in manifests. Logical phase metadata",
        "does not enable a capability or approve an MCP tool. `research.collect` is the",
        "registered model-visible SDK tool; native web/artifact calls need trusted composition.",
        "",
        "| ID | Kind | Version | Permissions | Effects | Timeout |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for manifest in manifests:
        rows.append(
            f"| `{manifest.id}` | {manifest.kind} | {manifest.version} | {', '.join(manifest.permissions) or 'none'} | {manifest.side_effect} | {manifest.timeout_seconds:g}s |"
        )
        files[Path("schemas") / f"{manifest.id}.input.json"] = serialized(
            manifest.input_schema
        )
        files[Path("schemas") / f"{manifest.id}.output.json"] = serialized(
            manifest.output_schema
        )
    rows += ["", "## Descriptions and contracts", ""]
    for manifest in manifests:
        example = examples[manifest.id]
        files[Path("examples") / f"{manifest.id}.request.json"] = serialized(
            example.request
        )
        files[Path("examples") / f"{manifest.id}.response.json"] = serialized(
            example.response
        )
        rows += [
            f"### {manifest.id}",
            "",
            manifest.description,
            "",
            f"Input: [JSON Schema](schemas/{manifest.id}.input.json). Output: [JSON Schema](schemas/{manifest.id}.output.json).",
            "",
            f"Source guide: `{manifest.docs_ref}`. Registration, permission checks and configured resource limits remain explicit.",
            "",
            f"Source: `{example.source}`.",
            "",
            "Consumers: " + example.consumers,
            "",
            example.context,
            "",
            "Failures: " + example.failures,
            "",
            f"Example request: [download JSON](examples/{manifest.id}.request.json).",
            "",
            "````{dropdown} Show example request",
            "```json",
            serialized(example.request).rstrip(),
            "```",
            "````",
            "",
            f"Example response: [download JSON](examples/{manifest.id}.response.json).",
            "",
            "````{dropdown} Show example response",
            "```json",
            serialized(example.response).rstrip(),
            "```",
            "````",
            "",
        ]
    files[Path("capabilities.md")] = "\n".join(rows)
    files[Path("research-flow.md")] = _FLOW
    for relative in files:
        target = output / relative
        if target.is_symlink() or any(
            parent.is_symlink() for parent in target.parents if parent != output.parent
        ):
            raise ValueError("reference paths must not traverse symlinks")
    paths = []
    for relative, content in files.items():
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        paths.append(target)
    return paths


_FLOW = """# Website research data flow

Logical phases describe a fixed workflow, not a data-driven code executor.
The optional model receives supplied snapshots and the sole registered evidence
tool. Sources, objectives and remote schemas remain untrusted data.

```{mermaid}
:zoom:

flowchart TB
accTitle: Bounded research turns public sources into a cited report
accDescr: A typed objective and explicit URLs enter a fixed plan. Scoped retrieval returns snapshots. Native or injected model extraction and exact quote verification produce a report saved in configured external artifact storage.
  subgraph scope["1. Scope"]
    direction LR
    request[Objective and URLs] -->|typed request| plan[Fixed plan]
  end
  subgraph evidence["2. Evidence"]
    direction TB
    crawl[Scoped retrieval] -->|snapshots| extract[Extract quotes]
    extract -->|candidate claims| verify[Verify exact quotes]
  end
  subgraph result["3. Result"]
    direction LR
    report[Cited report] -->|report JSON| artifact[External artifacts]
  end
  scope -->|allowed URLs and limits| evidence
  evidence -->|verified sources and claims| result
```

Web policy, model selection, MCP approvals, operational persistence and artifact
settings are separately composed. This graph grants no capabilities. TestModel
proves SDK wiring only; native extraction is lexical and does not prove accuracy.
"""
