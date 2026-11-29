# Service application

The FastAPI service and the component boundaries for future application features.

## Contents and boundaries

main.py creates FastAPI and includes the health router. resources.py is a composition point for optional models, history, and artifacts; the health route needs none of them. API adapters may call workflows; workflows coordinate agents/tools; contracts remain independent.

## Child folders

- [artifacts/](artifacts/README.md): Opt-in external output files and typed references for workflow results.
- [agents/](agents/README.md): Future runtime agents organized by bounded capability, distinct from coding assistants.
- [api/](api/README.md): Routes, request validation, status codes, and translation between HTTP and application outcomes.
- [config/](config/README.md): Explicit optional provider and external-history settings.
- [memory/](memory/README.md): Opt-in external run-history code, never in-repo data or automatic recall.
- [contracts/](contracts/README.md): Pydantic models shared across component boundaries, including health, task assignments, and completed run history.
- [tools/](tools/README.md): Future typed callables providing one capability to agents or workflows.
- [workflows/](workflows/README.md): Future orchestration of steps toward a defined user outcome.

## Work here

Run `uv run uvicorn app.main:app --reload --port 8767` from the repository root. Run `uv run pytest --cov=app` and `uv run mypy` after changes.

[Parent guide](../README.md) · [Shared instructions](../AGENTS.md) · [Ontology](../docs/architecture/ontology.md)

cli.py exposes doctor and safe source-template initialization; scaffold.py creates
an independently named local project without copying delivery history or settings.
