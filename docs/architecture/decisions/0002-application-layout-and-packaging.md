# ADR 0002: Preserve app/ and package the local application

Status: implementation direction from the approved plan; independent review pending.

## Context

R0 verified a working FastAPI scaffold and the gaps in planning/gap-matrix.md.
The plan requires a working research slice while preserving compatible assets.

## Decision

Keep the existing app/ boundaries and standard Ruff/Black/mypy/uv toolchain. Add local editable application packaging and agentctl entry point so generated apps import outside their source directory. This is not a published governance library or central platform dependency.

## Alternatives and limits

Moving to the illustrative src/ tree adds churn without a behavioral benefit; leaving package=false cannot satisfy A03.

## Migration and rollback

Existing imports and service endpoints stay compatible. Rollback restores the previous pyproject/lockfile and source.
