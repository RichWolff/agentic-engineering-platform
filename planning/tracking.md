# Agent application implementation tracking

Baseline: f615f9d7f4442ed9cf93640e22499b735fdcb1a9. R0 evidence was recorded
before application changes. Inputs in .planning/ remain the requested scope.

| Release | Status | Actual evidence / remaining work |
|---|---|---|
| R0 Discovery | PASS | discovery-report, gap-matrix, backlog, ADRs, evidence/baseline.json; ten baseline commands passed |
| R1 Engineering | PASS locally | Locked app/CLI bootstrap, safe init, quality negatives, non-root image, strict docs; hardened CI candidate prepared |
| R2 Runtime | PASS locally | Typed manifests/registries, actual SDK tools, bounded checkpoints and migrations; r2-runtime.md |
| R3 Integrations | PASS locally | Real stdio/Streamable HTTP, reviewed schema hashes, bounded validation and synthetic ports; r3-integrations.md |
| R4 Research | PASS locally | Shared API/CLI cited workflow, source artifacts, idempotency/recovery, common native skills and explicit MCP search/profile config; r4-research.md |
| R5 Hardening | PASS local scope | 11 measured controls, security scans, fresh/prior SQLite/PostgreSQL, owned digest deployment/backup/compatible rollback and manual schedules; live target unconfigured |
| R6 Template GA | PASS local implementation and integration | Five executable generators, offline references, coding skills and fresh-project verification; protected changes approved by the user and integrated; no public release claimed |

No production deployment, publishing, remote setting change, or live inference
has occurred. R0 audit observed the remote template flag disabled and main unprotected; those
settings were not changed by this implementation.
Existing runtime memory/artifact schemas are preserved. License is not specified;
owner selection is a publication prerequisite, not something implementation invents.

## Story evidence

Future entries record actual test written first, RED command/exit/reason before
implementation, GREEN command/results, refactor verification, review findings,
coverage/evals/docs/deployment evidence and limitations. Do not mark a release
complete without its applicable acceptance criteria.

## Independent discovery passes

Architect, security/platform and framework subagents performed read-only audits.
The framework pass verified an actual Pydantic AI TestModel calling an async tool
without model requests. These are discovery reviews, not implementation approval.

## Risks and decisions

- SSRF/rebinding: validate and pin destinations at the connection boundary.
- MCP discovery is not authorization: default-deny, snapshots, namespaces.
- Recovery state is separate from completed history; migrations verified separately.
- Use owned disposable Docker/Postgres resources; never prune unrelated resources.
- No invented license, live model quality, production readiness or remote controls.


### R1 initial engineering slice

- Tests written first: tests/engineering/test_bootstrap.py, test_initialization.py,
  test_container.py. Standard-tool negatives are characterization tests.
- RED: readiness returned404; outer unknown config did not raise; source-external
  import returned1 with ModuleNotFoundError; CLI after Typer installation returned1
  for absent app.cli; initializer collection returned2 for missing app.scaffold.
- Container test first failed before Dockerfile existed (docker build exit1).
  Actual stdout lacked Docker stderr; no invented scanner result is asserted.
- GREEN: 20 focused bootstrap/init/API/resource tests passed; actual non-root
  Docker image answered /ready and /health (1 container test passed). Polling was
  refactored to tolerate the initial connection reset before Uvicorn starts.
- Dependencies installed on Python3.14: SQLAlchemy2.0.58, Alembic1.20.1,
  mcp1.30.0, Typer0.29.3; standard lint/mypy passed.
- Local application packaging satisfies installed imports without distributing a
  governance platform. Existing routes and external history/artifact schemas remain.
- Publication, remote CI execution and deployment target are not configured/run.

- Full R1 regression: 67 passed, 1 container test deselected in the default suite;
  container suite separately passed. Branch-aware aggregate coverage89.33%.
- First coverage-enabled run collected67 passing tests but failed combining
  child statement/branch coverage after a test changed cwd. Explicit
  --cov-config=pyproject.toml and --cov-branch fixed the subprocess inheritance;
  rerun exited0. This was not silently treated as a passing first run.
- Four standard-tool negative characterization fixtures passed; Ruff/mypy and
  strict Sphinx passed after removal of an unused test import.


## Final integrated candidate

- Deterministic full run: **379 passed, 6 explicit container/PostgreSQL cases
  deselected**, 79.55 seconds. **94.63% statement coverage, 92.67% combined
  line/branch coverage**; branch-only coverage 84.73%. The existing 80% global
  gate remains unchanged. No blanket skips or new coverage exclusions.
- The first final shell was externally terminated with exit143 before a result;
  it was not counted as a pass. The complete rerun above finished successfully.
- Final PostgreSQL selection: **3 passed, 382 deselected** in14.85 seconds, using
  uniquely owned disposable containers. Includes fresh/N-1 migrations and schedule
  replay/baseline/artifact persistence.
- Runtime evaluation: **11/11 controls**, 6 exact claims checked,
  citation precision1.0, 15 TestModel requests and8 tool calls. This is mechanism
  evidence, not live-model quality. Retained summary lives outside the repo.
- Strict mypy141 sources, Ruff, Black, all required pre-commit hooks, strict
  Sphinx, actual HTTP startup/root navigation and local sdist/wheel build passed.
- pip-audit/Bandit/actionlint/Trivy passed; CycloneDX SBOM produced. No known
  dependency vulnerabilities or selected high/critical scan findings.
- Chromium:24 desktop/narrow page visits,12 rendered graph checks; no syntax
  errors, clipped SVG labels, page overflow or header wrapping. Actual screenshots
  inspected. Two dense graph phases were made vertical and rechecked.
- Original reviewer RED cases for state/permissions/schema/cleanup/configuration
  were fixed and independently retested. See A24 and runtime-evaluation evidence.
- Fresh generated project locked bootstrap, make verify, build and cited demo
  passed;3 actual generated Docker tests passed in92.11 seconds. See
  evidence/final-verification.md and acceptance-results.md.

## Protected review and approval

The automatic approval reviewer rejected an optional CI-settings edit and then
rejected committing the complete staged candidate because AGENTS.md and
.engineering/project.yaml are protected governance. Existing AGENTS.md lines71–73
require independent human review of policy, CI, security and ownership controls.
The rejected optional workflow edit was not applied; no bypass was attempted.
The candidate was prepared in /tmp/agent-application-v1 on
feature/agent-application-v1. The user subsequently approved the protected changes
and AGENTS.md changes explicitly:

> i approve the the protected changes. and the agents.md changes

The approved protected diff has SHA256
`56bb2df255993a68c238ac2271f945da538fb0495b829dead0f17c72c2fc13ee`.
It was rechecked against the candidate after approval and matches exactly.
This authorizes the local commit and workspace feature-branch integration;
remote publication, deployments and settings remain outside this action.
See evidence/protected-approval.md for the authorization record and, after
integration, evidence/workspace-integration.md for the exact implementation SHA.


## Workspace integration complete

Implementation e91d91572f537e7ae81cd2d4024e64bf8261a2df is integrated into the
original workspace on feature/agent-application-plan. The approved protected
content hash matches the committed diff. Locked sync,31 installation-sensitive
regressions, CLI doctor, real HTTP smoke and strict docs passed there. The final
follow-up records evidence only; the full implementation checks above remain
valid for unchanged code. See evidence/workspace-integration.md.
