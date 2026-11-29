# Agent application implementation tracking

Baseline: f615f9d7f4442ed9cf93640e22499b735fdcb1a9. R0 evidence was recorded
before application changes. Inputs in .planning/ remain the requested scope.

| Release | Status | Actual evidence / remaining work |
|---|---|---|
| R0 Discovery | PASS | discovery-report, gap-matrix, backlog, ADRs, evidence/baseline.json; ten baseline commands passed |
| R1 Engineering | PASS (initial harness) | Local editable app/CLI, strict outer config, safe init, readiness, Makefile and real non-root container test; further CI hardening belongs to R5 |
| R2 Runtime | NOT STARTED | Contracts, actual Agent, bounded execution, recovery state |
| R3 Integrations | NOT STARTED | Real local MCP sessions, policies, synthetic ports |
| R4 Research | NOT STARTED | Fixture cited report end-to-end |
| R5 Hardening | NOT STARTED | Adversarial/migration/container/recovery proof |
| R6 Template GA | NOT STARTED | Generators/catalogs/fresh-project/review evidence |

No production deployment, publishing, remote setting change, or live inference
has occurred. Current remote template flag is false and main is unprotected.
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
