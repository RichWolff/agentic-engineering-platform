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

## R2.3/R2.5 — explicit bounded steps and safe failures

Tests first: tests/runtime/test_steps.py. Red: pytest on that module, exit 2
because app.runtime.steps did not exist (/tmp/r2-red-steps.log). First green:
11 tests passed, including real persisted dependency bindings, two-worker
concurrency bound, completed-checkpoint reuse after failure/recovery, deadlines,
propagated cancellation, bounded eligible read retries, predicate skips, and
cycle/missing/duplicate/binding/max-step rejection before run starts.

Five further policy regressions were genuinely red before fixes
(/tmp/r2-red-policy-review.log): mutable SDK schema drift after registration,
property/literal keys named title incorrectly discarded by canonicalization,
SDK usage limits miscategorized as step failure, premature successful run with
unfinished steps, and corrupted state leaking raw enum text. They now pass.
Schema normalization now visits schema keywords only; const/default/examples and
properties/definitions names remain meaningful data. Selection rechecks SDK
schemas; terminal success requires all bound steps succeeded/skipped. Public DB
corruption and upstream token-budget errors have safe categories.

Independent security review additionally identified direct SQLite URL aliases
into checkout subdirectories and implicit prebuilt-engine trust. Corrected
subdirectory reproducer failed before the fix
(/tmp/r2-red-direct-url-subdir.log); injected-engine test also failed before
explicit trust was required (/tmp/r2-red-direct-url.log). Constructor resolves
and canonicalizes the actual engine URL before checking Git ancestors; injected
Engine requires trusted_engine=True with documented caller responsibility.
A divergent Alembic-head regression failed with raw CommandError before readiness
and revision inspection were safely categorized (/tmp/r2-red-divergent-migrations.log).

SQLite file state now uses NullPool: each short transaction closes its connection,
removing genuine unclosed-database warnings observed during coverage; no warning
filters or blanket suppression were introduced. Explicit in-memory tests and
trusted caller pools retain their selected lifecycle.

## PostgreSQL verification

Actual disposable containers use pinned postgres image digest
sha256:f9cf3e1f0066f0eb0c48707d864f0ac5941e9ff454a072077d97a4d278d07d73,
unique names/owner labels, ephemeral localhost ports and generated test-only
credentials. Tests close pools and remove only the owned container in finally.
Initial run: fresh passed, N-1 startup failed with storage_unavailable. Probe
was corrected from initialization Unix-socket readiness to TCP readiness; rerun:
2 passed in 8.85s. docker ps filtered to this test-owner label returned no remaining
containers. Clean/prior-schema migrations and checkpoint/idempotency semantics
were verified against actual PostgreSQL, not mocked transport. No production or
existing database was accessed. Tests are explicitly marked postgresql and are
excluded from the normal default suite.

Current focused verification: 41 passed, 2 PostgreSQL cases deselected; strict
mypy (20 files) and Ruff passed. PostgreSQL is separately verified as above.
Final coverage and complete regression are recorded in the next verification pass.
No release, deployment or independent human approval is claimed by this evidence.

Final focused command: pytest tests/runtime tests/persistence
 tests/agents/test_factory.py with coverage restricted to the new runtime,
persistence, profile/settings, agent factory and runtime contracts;
`--cov-fail-under=90` passed. Result: 41 passed, 2 separately marked PostgreSQL
tests deselected; 93.60% statement coverage and 90.52% combined statement/branch
coverage. No unclosed-database warnings remained. Coverage supplements the
negative permission, drift, budget, cancellation and state tests above.

## Full-regression integration correction

The first full-worktree pytest/mypy run failed collection because the new
persistence test_repository.py/test_settings.py basenames collided with existing
foundation test modules in the repository's default import mode. Renamed only
the new modules to test_run_repository.py/test_persistence_settings.py; no global
import-mode change, test skip, assertion change or coverage relaxation was made.
Earlier command logs retain the historical filenames accurately. Exact f415e59
PostgreSQL retest: 2 passed in 9.20s; no owned containers remained. Strict Sphinx
also passed at that commit. Full-regression rerun follows the naming correction.

## Domain-owned completion and private SQLite creation

Root requested artifact finalization ownership without scanning arbitrary output
JSON. Added three tests first; all failed on absent finalize_run, newly created
namespace mode 0775 instead of 0700, and readiness creating an empty SQLite file
(/tmp/r2-red-domain-finalization.log). execute_steps now accepts finalize_run=True
by default; False leaves successful checkpoints running for the domain's explicit
repository.finish(..., artifacts=[typed refs]) transaction. Failure/cancel behavior
is unchanged. New SQLite parents use 0700 and new files use 0600; existing modes
are preserved. Missing-file readiness/session calls do not create a database
before explicit migration.

Green focused suite: 44 passed, 2 PostgreSQL tests deselected; 90.68% combined
statement/branch coverage at the new-code 90% gate. Strict mypy and Ruff pass.
Earlier full regression after module renaming: 108 passed, 3 integration tests
excluded by their explicit markers, 89.71% combined global coverage against the
repository's existing 80% threshold; strict mypy checked 66 source files. Standard
pre-commit hooks, real HTTP startup/redirect/health and pip-audit all passed;
pip-audit found no known vulnerabilities. These are author checks, not approval.
