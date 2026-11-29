# HTTP adapters

Routes, request validation, status codes, and translation between HTTP and application outcomes.

## Contents and boundaries

health.py implements GET /health and returns a HealthResponse; GET / redirects browsers to /docs. Keep orchestration in workflows and shared models in contracts.

## Work here

Add endpoint behavior tests under tests/api. GET /health means process liveness only; /docs and /openapi.json expose the public API.

[Parent guide](../README.md) · [Shared instructions](../../AGENTS.md) · [Ontology](../../docs/architecture/ontology.md)

GET /ready reports configured core-service readiness separately from liveness.
