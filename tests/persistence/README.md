# Persistence and migration tests

Test actual SQLite migrations, prior-data upgrades, operational transitions,
idempotency conflicts, safe snapshots and recovery using disposable files.
State configuration tests prove the destination is explicit and external.

Run `uv run pytest tests/persistence`. Tests marked postgresql use uniquely owned
Docker PostgreSQL containers and are selected separately with `-m postgresql`;
normal model-independent tests do not require Docker or production credentials.
No test connects to existing user databases or removes unrelated resources.

[Parent guide](../README.md) · [Implementation](../../app/persistence/README.md)
