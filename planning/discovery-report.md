# R0 discovery report

Baseline source: `f615f9d7f4442ed9cf93640e22499b735fdcb1a9`.
Tracked files were clean; user-supplied .planning/ was untracked. No existing
application files or remote settings changed during the audit.

## What works and will be preserved

- Python 3.14+, uv locking, strict mypy, Ruff, Black, pytest/coverage and Sphinx
  already work: pyproject.toml:1-61. The project is currently virtual/nonpackaged
  (lines 8-9); provider SDK extras are optional (line 22).
- FastAPI creates independent instances without connections at import time:
  app/main.py:8-15. /health is liveness; / redirects to /docs.
- ModelSettings and build_model require explicit model/provider configuration
  and exclude keys from dumps: app/config/models.py:14-88. No actual Agent exists.
- Explicit optional dependency composition exists: app/resources.py:31-39.
  AppSettings currently does not reject unknown outer fields:
  app/config/runtime.py:10-15. Characterize before extending it.
- External atomic artifacts (app/artifacts/store.py:55-95) and completed-run
  history (app/memory/store.py:113-205) are useful adapters. RunRecord only models
  completed success/failure (app/contracts/history.py:14-21), not recovery state.
- app/agents, app/tools and app/workflows are extension placeholders (their
  READMEs:7). The current evaluator grades declared coding handoffs, not agent
  behavior or citation accuracy: evals/evaluate.py:7-50.
- CI has six independent jobs and aggregate quality-gate; retain check IDs:
  .github/workflows/ci.yml:13-85. Third-party action tags are mutable; add immutable
  pins, concurrency/timeouts, real integration/container/migration verification.
- Sphinx/MyST/PyData/RTD and Pages work: docs/conf.py:19-94,
  .readthedocs.yaml:1-16. README publication tolerates absent guides:
  scripts/folder_docs.py:52-55. Do not restore layout/site-conformance validators.

## Verified baseline

A git archive of the baseline was initialized in an isolated /tmp checkout with
a fresh uv environment. All ten commands in evidence/baseline.json exited 0:
locked all-groups install, standard pre-commit, Ruff, Black, mypy, pytest,
synthetic eval examples, real HTTP startup, pip-audit, strict Sphinx.
**57 tests passed, no skips, 90.95% application coverage**; dependency audit found
no known vulnerabilities. These are baseline outcomes, not evidence for future code.
Tool versions: Python3.14.10, uv0.13.10, Docker29.2.1, Compose5.0.2, psql17.8.
Docker daemon is reachable. No container/image/migration was built in discovery.

## Verified remote facts and limits

Read-only GitHub API: public repository, template flag false, main protected=false,
no repository rulesets returned; branch-protection endpoint returns404 "Branch not
protected". github-pages environment has only a branch_policy protection rule.
No LICENSE file/license metadata is present. Do not invent a license or infer
actual protection from YAML. Enabling settings/publishing/deployment is not
part of local implementation without a configured target and authorization.

## Gaps and chosen direction

Preserve app/ rather than moving working code to the illustrative src/ tree.
Add local application packaging/CLI, not a published governance dependency.
Use upstream Pydantic AI agents, tools and model doubles. Add small typed
manifests and fixed research orchestration, not a general orchestration engine.
Use SQLAlchemy/Alembic for separate transactional run/step/checkpoint state,
SQLite for credential-free local use and PostgreSQL in Compose/disposable tests.
Existing external completed history and artifacts keep their current semantics.
Add SDK MCP stdio/HTTP clients, synthetic servers, default-deny capability
snapshots, and synthetic external contracts only. Native public web retrieval
must pin approved DNS destinations at connection time, validate redirects and
cap bytes/time/pages; a preflight DNS check alone is insufficient.

## Review passes actually performed

Separate read-only architect, security/platform, and framework agents supplied
source-cited audits. Framework agent ran an offline Pydantic AI TestModel tool
invocation with ALLOW_MODEL_REQUESTS=False. No implementation acceptance,
independent approval, live model accuracy, live MCP deployment, or production
readiness has been established. Missing capabilities are mapped in gap-matrix.md.
