# Delivery tracking (copy to planning/tracking.md)

Current status: NOT STARTED. No checkout audited.

| Release | Status | Evidence / blocker |
|---|---|---|
| R0 Discovery | NOT STARTED | Repository access required |
| R1 Engineering | NOT STARTED | R0 |
| R2 Runtime | NOT STARTED | R1 |
| R3 Integrations | NOT STARTED | R2 |
| R4 Research | NOT STARTED | R2/R3 contracts |
| R5 Hardening | NOT STARTED | R4 |
| R6 Template GA | NOT STARTED | R5 |

## Story evidence template
- Story ID / requirement IDs:
- Baseline and acceptance criteria:
- Test written first (path, name, commit if available):
- RED command, exit status and expected failure:
- Minimal implementation (paths):
- GREEN command and result:
- Refactor and regression commands/results:
- Coverage / eval evidence:
- Security / docs / deployment evidence where applicable:
- Reviewer findings and remediation:
- Risks, decisions and deviations:
- Status (NOT STARTED / IN PROGRESS / BLOCKED / PASS / FAIL):

## Decision log
| ADR | Decision | Alternatives | Evidence | Status |
|---|---|---|---|---|

## Risk register
| Risk | Mitigation | Owner | Status |
|---|---|---|---|
| Existing template incompatibility | Audit first; preserve working capabilities | Architect | Open |
| Scope creep | One research vertical slice; no real domain adapters | Product lead | Open |
| False test confidence | Red/green records, real transport tests, separate live eval | QA | Open |
| MCP injection or excessive permissions | Default deny, untrusted payloads, allowlists | Security | Open |
| Unsafe deployment or migration | Disposable verification, backup, compatible rollback | Platform | Open |
| Downstream drift | Versioned standards and upgrade guidance | Platform | Open |

## Current execution evidence

R0 discovery and baseline are now recorded in [planning/tracking.md](../planning/tracking.md).
The original planning status above is historical input; follow the evidence ledger
for actual implementation/review status.
