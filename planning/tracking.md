# Agent application implementation tracking

Baseline: f615f9d7f4442ed9cf93640e22499b735fdcb1a9. R0 evidence was recorded
before application changes. Inputs in .planning/ remain the requested scope.

| Release | Status | Actual evidence / remaining work |
|---|---|---|
| R0 Discovery | PASS | discovery-report, gap-matrix, backlog, ADRs, evidence/baseline.json; ten baseline commands passed |
| R1 Engineering | NOT STARTED | Packaging, CLI/verify, initialization, container/readiness required |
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
