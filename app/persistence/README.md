# Operational run state and recovery

RunRepository uses short SQLAlchemy transactions and packaged Alembic revisions
for queued/running/succeeded/failed/cancelled runs and per-step checkpoints.
This is separate from legacy completed JSON history in app/memory and from
external artifact content. Existing history files are never migrated or deleted.

Choose an absolute external SQLite URL or PostgreSQL+psycopg URL explicitly,
construct the repository, then call migrate before create. PersistenceSettings
can resolve a user-selected external root/project to `<root>/<project>/state.sqlite3`;
its database_url credentials are excluded from repr and dumps. is_ready checks
both the migration head and readable operational tables.

create accepts workflow ID/version, JSON request/configuration and an optional
idempotency key scoped to owner/workflow/version. Identical replay returns the
same run; changed input/configuration rejects the key. Inputs/configuration are
snapshots with known secret fields redacted, not model conversation memory.

bind_steps freezes declared metadata, start claims one queued run, start_step
records an attempt, and checkpoint stores its output/status. finish completes
the run; fail/cancel store public categories. recover explicitly requeues
interrupted work and preserves succeeded/skipped checkpoints. Call close when
the owner no longer needs the pool. A finished success cannot be recovered.

Checkpoint reuse is not distributed exactly-once delivery: a crash between an
external effect and its database checkpoint may require domain recovery. The
reference application is read-only externally. Artifact retention and backups
remain user-owned; no repository operation deletes external artifact files.

Run `uv run pytest tests/persistence`; PostgreSQL transport tests, when present,
are separately marked postgresql and use only uniquely owned disposable containers.
Migrate fresh/prior schemas before changing a revision; never edit an applied
revision. Application rollback is safe only while its expected schema remains
compatible. Do not run destructive downgrade against user data automatically.

[Parent guide](../README.md) · [Runtime](../runtime/README.md)

New SQLite namespace directories are created with mode 0700 and new database
files with mode 0600. Existing directory/file modes are not changed; operators
own existing access policy. Missing-file readiness and pre-migration state calls
do not create an empty database. Actual migrations are an explicit write action.

`latest(owner=..., workflow_id=..., workflow_version=..., status=...)` and
`latest_successful(...)` filter in SQL before selecting one recent record.
Manual schedule ticks use separate owner namespaces per schedule ID/version,
so comparison baselines do not depend on scanning a bounded recent-runs list.
These read methods add no migration or automatic execution.
