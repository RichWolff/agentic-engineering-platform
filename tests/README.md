# Behavior verification

Tests demonstrating public behavior and component interactions without external services.

## Contents and boundaries

Mirror application boundaries. Test invalid inputs and failure behavior as features arrive; default tests must never depend on paid model calls.

## Child folders

- [foundations/](foundations/README.md): Task/eval contracts, offline provider construction, repository identity, and external history isolation.
- [agents/](agents/README.md): Default live-inference denial and actual bounded SDK behavior.
- [api/](api/README.md): Tests for health JSON, OpenAPI discovery, and interactive docs availability.
- [tools/](tools/README.md): Native retrieval, URL/DNS/robots/budget/security and local protocol behavior.
- [workflows/](workflows/README.md): Future tests of orchestration decisions, completion, and failure handling.

## Work here

Write a failing behavior test first, implement, then refactor. Run `uv run pytest --cov=app --cov-report=term-missing`; coverage must remain at least 80%.

[Parent guide](../README.md) · [Shared instructions](../AGENTS.md) · [Ontology](../docs/architecture/ontology.md)


Additional suites cover engineering/bootstrap and CLI, runtime contracts/tools,
persistence/migrations, real MCP transports and synthetic integrations, cited
research/recovery, manual schedule ticks, component generators/offline docs,
and owned local deployment/CI. Default tests sanitize ambient app configuration
and deny live model requests. Explicit `container` and `postgresql` markers run
owned disposable resources when selected; report their results separately.
