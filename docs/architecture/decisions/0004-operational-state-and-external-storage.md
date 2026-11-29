# ADR 0004: Separate recovery state from memory and artifacts

Status: implementation direction from the approved plan; independent review pending.

## Context

R0 verified a working FastAPI scaffold and the gaps in planning/gap-matrix.md.
The plan requires a working research slice while preserving compatible assets.

## Decision

Use SQLAlchemy/Alembic for transactional runs/steps/idempotency/checkpoints. SQLite provides credential-free local tests; PostgreSQL is the Compose/disposable integration backend. Keep legacy completed RunRecord/HistoryStore semantics and user-chosen external artifacts.

## Alternatives and limits

Repurposing completed history as mutable checkpoints loses lifecycle semantics. Forcing PostgreSQL for every offline unit test slows onboarding.

## Migration and rollback

Version migrations; test clean and prior-schema upgrade and preserve records. Never downgrade destructively or auto-delete user volumes; incompatible rollback requires an operator recovery plan.
