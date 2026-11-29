# Ordered implementation backlog

Estimates are engineering-effort ranges, not wall-clock promises. The baseline is
40 checked Python modules/57 tests; integration/security behavior dominates risk.
S=1–3h, M=3–8h, L=8–16h. Actual acceptance evidence governs completion.

| Stories | Vertical deliverable and first test | Depends on | Size |
|---|---|---|---|
| R0 | Audit, baseline, gaps, ADRs and tracking | source access | S |
| R1.1/R1.3 | Installable local application, CLI/bootstrap/verify and tested template init | R0 | M |
| R1.2/R1.5 | Preserve standard CI, test invalid code fixtures, strict docs | R0 | M |
| R1.4 | Ready endpoint + non-root Docker/Compose smoke/owned cleanup | R1.1 | M |
| R2.1 | Typed manifests/registry, invalid refs/duplicates/cycles fail before calls | R1 | M |
| R2.2 | Named model profiles and actual TestModel tool execution | R2.1 | M |
| R2.3/R2.5 | Bounded execution, policy, safe errors and traces | R2.1 | L |
| R2.4 | Transactional runs/steps/checkpoints, migration, idempotent resume | R2.1 | L |
| R3.1/R3.2 | Real synthetic MCP stdio + HTTP sessions and close on failure | R2 contracts | L |
| R3.3 | Allowlist/snapshot/namespaces/schema changes before calls | R3.1/R3.2 | M |
| R3.4/R3.5 | Capability-specific synthetic integration ports/config extensions | R2 contracts | M |
| R4.1 | Public fetch with pinned destination and redirect/content budgets | R2 contracts | L |
| R4.2/R4.3 | Fixture research: objective→evidence→cited report→persisted artifact | R2/R3 stable contracts | L |
| R4.4/R4.5 | Reuse analysis/comparison; optional MCP enrichment absent state clear | R4.3 | M |
| R5.1/R5.2 | Injection/SSRF/exhaustion suites; fresh/prior DB migration | R4 | L |
| R5.3/R5.4 | Owned disposable deployment/rollback, manual/scheduled change detection | R4 | L |
| R5.5 | Scans/action pins, SBOM/provenance, optional live suite | R1/R4 | M |
| R6.1/R6.2 | Component generators + practical coding skills/tests | R2/R3 contracts | L |
| R6.3 | Offline catalogs/schemas/OpenAPI/CLI/graphs generated during build | R4 | M |
| R6.4/R6.5 | Fresh-project full smoke, container demo, review/runbooks/upgrade | R5/R6.1 | L |

Implement only the fixed research vertical slice and necessary reusable primitives.
No restored README/layout/site-conformance scripts. Generated-output tests verify
real generated behavior, not a mandated folder shape. See ADRs for migration and
rollback. Remote settings, publishing and live deployment remain unconfigured.
