# Published project guidance

Task-oriented onboarding, folder guides, architecture, API reference, governance,
optional foundations and operations, including a provider-specific live-model
quick start for the bounded research agent.

## Contents and boundaries

index.rst is the front door, with navigation ordered Start here → Architecture →
Build & operate → Governance decisions → ADRs; foundations.md explains tasks, skills, evals, providers, and external history; operations.md covers the ops handoff, remote browser access, and background previews; security.md includes the canonical root SECURITY.md. conf.py composes Sphinx, publishes existing READMEs into ignored generated folder guides, and generates offline catalog/schema/API/CLI references. Missing folder READMEs do not block the build.

## Child folders

- [application/](application/README.md): Working research, configuration, extensions, security, operations and upgrades.
- [_static/](_static/README.md): Shared styles for readable Mermaid diagrams.
- [_templates/](_templates/README.md): Small Sphinx presentation overrides used by the existing PyData theme.
- [architecture/](architecture/README.md): The shared component vocabulary, permitted interactions, implemented data flow, agent boundaries, and tool rationale.
- [getting-started/](getting-started/README.md): Guides that get a new user from a template copy to a running service and first reviewed change.
- [governance/](governance/README.md): Mandatory controls, assignments, documentation standards, and administrator setup.
- [reference/](reference/README.md): Precise current service contracts and public API descriptions.

## Work here

Run `SPHINX_STRICT=1 uv run sphinx-build -W -b html docs docs/_build/html`. Follow docs/AGENTS.md and review rendered desktop/narrow layouts for UI or diagram edits.

[Parent guide](../README.md) · [Shared instructions](../AGENTS.md) · [Ontology](../docs/architecture/ontology.md)
