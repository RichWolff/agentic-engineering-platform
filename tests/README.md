# Behavior verification

Tests demonstrating public behavior and component interactions without external services.

## Contents and boundaries

Mirror application boundaries. Test invalid inputs and failure behavior as features arrive; default tests must never depend on paid model calls.

## Child folders

- [foundations/](foundations/README.md): Task/eval contracts, offline provider construction, repository identity, and external history isolation.
- [agents/](agents/README.md): Future tests of bounded application agent behavior.
- [api/](api/README.md): Tests for health JSON, OpenAPI discovery, and interactive docs availability.
- [tools/](tools/README.md): Future tests of callable capability contracts and side effects.
- [workflows/](workflows/README.md): Future tests of orchestration decisions, completion, and failure handling.

## Work here

Write a failing behavior test first, implement, then refactor. Run `uv run pytest --cov=app --cov-report=term-missing`; coverage must remain at least 80%.

[Parent guide](../README.md) · [Shared instructions](../AGENTS.md) · [Ontology](../docs/architecture/ontology.md)
