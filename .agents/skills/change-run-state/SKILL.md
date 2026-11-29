---
name: change-run-state
description: Add or change persisted run contracts, Alembic migrations or recovery behavior in this application.
---

# Change run state

Read app/persistence/README.md, docs/application/operations.md and the state ADR. Keep operational state distinct from completed history and artifacts.

1. Write a failing fresh/N-1 migration or recovery regression with meaningful retained data. Record RED before the migration/change.
2. Use a new immutable Alembic revision and typed contracts. Never edit an already applied revision or assume app rollback means DB downgrade.
3. State and artifacts live in operator-selected external paths. Test symlinks, permissions, invalid revisions and redacted database failures. No implicit repo-local DB or memory.
4. Test idempotency, checkpoints, status transitions and configuration drift. Resume only after the previous worker is stopped; do not claim distributed exactly-once execution.
5. Run SQLite and the explicitly selected disposable PostgreSQL tests. Document backup, compatibility and operator recovery. Run `make verify`; migration/deployment gates require independent review.
