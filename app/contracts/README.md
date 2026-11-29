# Boundary contracts

Pydantic models shared across component boundaries, including HealthResponse, TaskSpec, RunRecord, and ArtifactRef.

## Contents and boundaries

Keep inputs, outputs, validation, and serialization here. Import no API routes, workflows, agents, or tools. The health response forbids unknown fields and fixes status to ok. TaskSpec validates scoped assignments; RunRecord validates completed external history; records.py supplies shared validation. ArtifactRef records a saved output's ID, URI, media type, and size. Contracts do not execute tasks or decide storage locations.

## Work here

Test accepted and rejected records at the boundary. Document incompatible schema changes and migration before merging.

[Parent guide](../README.md) · [Shared instructions](../../AGENTS.md) · [Ontology](../../docs/architecture/ontology.md)

ReadyResponse is the explicit readiness contract; HealthResponse remains liveness.

`schedules.py` defines ScheduleSpec (disabled by default, versioned interval and
ResearchRequest) and ScheduleResult (persisted tick identity, source-hash delta,
comparison baseline and ResearchReport). They describe explicit manual ticks;
loading a record does not start a timer or permit provider/network access.
See [workflow usage and recovery boundaries](../workflows/README.md).
