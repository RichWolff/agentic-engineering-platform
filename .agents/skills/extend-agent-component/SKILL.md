---
name: extend-agent-component
description: Add a typed tool, skill, workflow, agent or synthetic integration using this template; use for bounded application extensions, not arbitrary repository work.
---

# Extend agent component

Read the root AGENTS.md and the affected folder README. Decide the entity using docs/architecture/ontology.md; do not turn a pure skill into an LLM agent unnecessarily.

1. Write a behavior test with valid, invalid and denied inputs. Run it and record its actual RED.
2. Use `uv run agentctl scaffold KIND NAME --root .` for a working typed example; adapt its manifest, permission, side effects, schema and version. Do not overwrite user files or replace existing framework features.
3. Keep external clients injected. Use Pydantic AI's TestModel or FunctionModel; default tests must not contact a provider. Tools register in ToolRegistry; discovery does not grant permission.
4. Implement to GREEN, then refactor. Exercise the generated behavior, strict typing and failure paths. Version incompatible contracts explicitly.
5. Update the local README, examples and offline catalog in app/catalog. Run `make verify`, then the applicable integration tests. Request exact-SHA independent review; no release permission is implied.
