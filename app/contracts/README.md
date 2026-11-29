# Boundary contracts

Pydantic models shared across component boundaries, including HealthResponse, TaskSpec, and RunRecord.

## Contents and boundaries

Keep inputs, outputs, validation, and serialization here. Import no API routes, workflows, agents, or tools. The health response forbids unknown fields and fixes status to ok. TaskSpec validates scoped assignments; RunRecord validates completed external history; records.py supplies shared validation. Contracts do not execute tasks or decide storage locations.

## Work here

Test accepted and rejected records at the boundary. Document incompatible schema changes and migration before merging.

[Parent guide](../README.md) · [Shared instructions](../../AGENTS.md) · [Ontology](../../docs/architecture/ontology.md)
