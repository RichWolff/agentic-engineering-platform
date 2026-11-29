# Boundary contracts

Pydantic models shared across component boundaries, starting with HealthResponse.

## Contents and boundaries

Keep inputs, outputs, validation, and serialization here. Import no API routes, workflows, agents, or tools. The health response forbids unknown fields and fixes status to ok.

## Work here

Test accepted and rejected records at the boundary. Document incompatible schema changes and migration before merging.

[Parent guide](../README.md) · [Shared instructions](../../AGENTS.md) · [Ontology](../../docs/architecture/ontology.md)
