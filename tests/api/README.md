# HTTP contract tests

Tests for health JSON, OpenAPI discovery, interactive docs availability, and the root redirect.

## Contents and boundaries

test_health.py creates an independent FastAPI instance per test through create_app. Add route tests here, not deployment scripts.

## Work here

Run `uv run pytest tests/api -v`. The real-process startup check is separate in scripts/smoke_service.py.

[Parent guide](../README.md) · [Shared instructions](../../AGENTS.md) · [Ontology](../../docs/architecture/ontology.md)
