# Owned agent application

`main.py` composes FastAPI and `cli.py` composes agentctl. The CLI adapts the
bounded research service and offers a separate tool-free direct chat command.
Contracts validate shared data; skills reuse procedures; Pydantic AI agents
receive explicitly registered tools; native tools and MCP/synthetic integrations
isolate external I/O. Runtime and persistence provide permission-aware tool
registration, budgets, checkpoints and migrations. `resources.py` wires optional
model, external history and artifact adapters.

Select external storage explicitly. Imports perform no network/database work.
Use fixture mode for deterministic SDK execution without credentials. Read each
child README and [the ontology](../docs/architecture/ontology.md). Run
`make verify` and affected disposable integration checks before handoff.
[Parent guide](../README.md) · [Instructions](AGENTS.md).
