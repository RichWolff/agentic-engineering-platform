# ADR 0007: Extend working standards without scaffold-conformance gates

Status: implementation direction from the approved plan; independent review pending.

## Context

R0 verified a working FastAPI scaffold and the gaps in planning/gap-matrix.md.
The plan requires a working research slice while preserving compatible assets.

## Decision

Preserve current CI check IDs, Python3.14 minimum, Sphinx/PyData/MyST/RTD and optional README publication. Add standard security/action checks, integration tests and offline generated capability/schema/API/CLI catalogs. Generate ignored docs during build, not by contacting live integrations.

## Alternatives and limits

Do not restore deleted layout/README/site validators or replace working Black with another formatter without need. CI validates behavior and generated examples, not a mandatory folder layout.

## Migration and rollback

Document new command/dependency requirements; retain current aggregate check compatibility. Rollback reverts source/CI/lock changes and rebuilds docs.
