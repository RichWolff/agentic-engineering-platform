# Requirement gap matrix

Source line references describe baseline f615f9d. Unknowns remain explicit.

| Requirement | Release | Current evidence | Target/gap | Decision | Priority | Dependencies | Risk | Acceptance test |
|---|---|---|---|---|---|---|---|---|
| A01 | R0 | pyproject.toml:1-61; app/main.py:8-15 | Audit/baseline/ADRs | extend | P0 | none | Low | Recorded commands and traceable matrix |
| A02 | all | tests/AGENTS.md:3-7 | TDD ledger per story | preserve/extend | P0 | A01 | Medium | Actual red output before implementation |
| A03 | R1/R6 | pyproject.toml:8-9 | Generated app installs outside source | extend | P0 | A01 | Medium | Temp generated app uv sync/import/CLI |
| A04 | R2 | app/contracts/tasks.py:17-42 | Runtime capability/workflow contracts | extend | P0 | R1 | Medium | Duplicate/version/config/graph negatives |
| A05 | R2 | app/config/models.py:59-88 | Actual typed Agent executes tool | extend | P0 | A04 | Medium | TestModel tool invocation, no network |
| A06 | R2 | app/contracts/history.py:14-21 | Bounded steps/state/resume | extend | P0 | A04 | High | Budgets/cancellation/retry/idempotency tests |
| A07 | R3 | No MCP implementation under app/ | Actual local stdio and HTTP sessions | extend | P0 | A04 | High | Synthetic-server transports and teardown |
| A08 | R3 | No MCP approval/snapshot config | Namespace/default-deny/schema drift | extend | P0 | A07 | High | Denied calls and changed schema rejected |
| A09 | R3 | app/tools/README.md:7 | Synthetic platform/data protocols | extend | P1 | A04 | Medium | Register synthetic adapter without core edits |
| A10 | R2 | app/config/models.py:14-88 | Named model profiles | preserve/extend | P0 | R1 | Low | Explicit compatible/hosted configuration |
| A11 | R4 | app/api/health.py:11-20 | Research produces cited persisted artifact | extend | P0 | R2/R3 | High | Fixture API/CLI end-to-end |
| A12 | R4/R5 | app/memory/store.py:17-46 | SSRF/injection/permission defense | extend | P0 | A11 | High | Rebinding/redirect/payload adversarial cases |
| A13 | R4 | No reusable research skills | Document analysis and snapshot comparison | extend | P1 | A11 | Medium | Common typed extraction/claim validation |
| A14 | R6 | No component generators | Typed tool/skill/workflow/agent/integration generators | extend | P1 | A04 | Medium | Generate/import/run/docs tests |
| A15 | R1/R5 | .github/workflows/ci.yml:13-85 | Offline deterministic CI | preserve/extend | P0 | R1 | Medium | No credentials/outbound-model test suite |
| A16 | R5 | .github/workflows/ci.yml:49-63 | Security/action scans and redaction | extend | P0 | R1 | High | Bandit/actionlint/audit/secret/adversarial checks |
| A17 | R6 | docs/conf.py:19-94 | Offline generated catalogs/schema/API/CLI | extend | P1 | A04 | Medium | Deterministic generation, strict Sphinx |
| A18 | R1/R5 | No deployment files | Non-root image and readiness | extend | P0 | R1 | Medium | Disposable build/start/readiness/user check |
| A19 | R2/R5 | No transactional DB or migrations | Fresh/prior schema migrations | extend | P0 | A06 | High | SQLite and disposable Postgres upgrade/preflight |
| A20 | R5 | No configured staging/production target | Disposable staging procedure | extend; live defer | P1 | A18/A19 | High | Local target verification; live status explicit |
| A21 | R5 | scripts/smoke_service.py:14-59 | Owned cleanup and compatible rollback | extend | P0 | A18/A19 | High | Failure injection; unrelated resources preserved |
| A22 | R6 | docs/getting-started/create-project.md:1-30 | Template init and upgrade guide | extend | P1 | A03 | Medium | Fresh repo bootstrap and names substitution |
| A23 | R6 | .agents/skills/add-typed-api-endpoint/SKILL.md:1-35 | TDD extension guides | preserve/extend | P1 | A14 | Low | Guides match actual generators and verify command |
| A24 | all | Read-only discovery role passes only | Independent product/architect/security/QA/docs evidence | extend | P0 | implemented slices | High | Reviewer findings, fixes and retests recorded |

Real business/data connectors, arbitrary code execution, workflow builders and swarms are deferred/out of scope. Live inference accuracy, license choice, remote settings and public deployment cannot be claimed from local fixtures.
