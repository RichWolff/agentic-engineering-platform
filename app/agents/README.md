# Bounded runtime agents

`factory.py` builds actual Pydantic AI Agents from validated AgentSpec and a
permission-filtered ToolRegistry. `research.py` extracts typed exact quotes from
supplied snapshots using only its declared evidence tool. The separate CLI chat
command constructs a tool-free agent for direct model messages and keeps history
in process memory only. SDK usage/deadline limits bound research requests, tool
calls and tokens. The deterministic fixture uses TestModel; unsupported claims
are rejected after model output validation.

These are application agents, distinct from coding roles in `.engineering/`.
Use injected dependencies, explicit profiles and tools; imports make no model
requests. Test positive, denied, malformed, unsupported and budget behavior.
`uv run pytest tests/runtime tests/research --no-cov`.
[Parent guide](../README.md) · [Ontology](../../docs/architecture/ontology.md).
