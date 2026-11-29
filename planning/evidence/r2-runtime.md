# R2 runtime implementation evidence

Baseline: R1 `557db02`, isolated `/tmp/agent-runtime-core`, branch
`feature/runtime-core`. Scope: assigned contracts/runtime, registry/agents,
profiles/persistence settings, SQLAlchemy/Alembic state and step helper/tests.
Legacy RunRecord, HistoryStore, and ArtifactStore are preserved.

## R2.1/R2.2 — manifests, registry, SDK agent

Tests first: tests/runtime/test_registry.py and tests/agents/test_factory.py.
Red: `.venv/bin/python -m pytest tests/runtime/test_registry.py tests/agents/test_factory.py -q`, exit 2,
failed importing absent app.contracts.runtime/app.agents.factory (captured locally
in /tmp/r2-red-registry.log). Green: same command, 6 passed. Strict mypy on
these implementation/test paths and Ruff passed. Tests invoke a real registered
SDK tool via Pydantic AI TestModel, reject schema drift, deny missing permissions,
reject mutation retry metadata and unknown/ambiguous/duplicate capability IDs.
Model profile dumps exclude synthetic credentials; no live inference occurs.

Status: partial R2 delivery. Repository/checkpoint and execution helper work
continues; no release, production deployment, or independent approval claimed.

## R2.4 — operational state, migrations and recovery

Tests first: tests/persistence/test_repository.py and test_settings.py. Red
commands were pytest on each new test module, exit 2 for missing repository and
persistence-settings modules (local logs /tmp/r2-red-persistence.log and
/tmp/r2-red-state-settings.log). Minimal implementation adds SQLAlchemy rows,
packaged Alembic 0001/0002, explicit settings and RunRepository. Green focused
registry/agent/persistence command: 22 passed. Strict mypy (17 source files) and
Ruff passed. Fresh SQLite migration, populated N-1 schema upgrade, changed
idempotency request, unknown revision readiness/migration failure, completed-step
recovery and secret-field exclusion are exercised against actual database calls.
No legacy completed history schema or external artifact files are changed.

## Independent review feedback addressed

Root found missing token limits and unused/duplicate agent-tool references.
Test-first command on tests/agents/test_factory.py produced five failures:
four expected ValidationErrors were not raised, and ExecutionLimits rejected the
absent max_tokens field rather than enforcing SDK usage. Added max_tokens to
limits, supplied it to upstream UsageLimits, and reject duplicate selections or
unused/malformed version references. The 22-test green run includes these cases.
