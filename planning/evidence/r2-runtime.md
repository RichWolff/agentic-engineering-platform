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
