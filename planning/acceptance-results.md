# Acceptance evidence for the implemented candidate

The R0 matrix describes baseline gaps; this ledger records the current local
candidate. See [final verification](evidence/final-verification.md) for commands,
counts and limits. PASS means the stated local behavior was executed, not remote
CI success, human approval or production deployment.

| ID | Status | Actual evidence |
| --- | --- | --- |
| A01 | PASS | Discovery, baseline, gap/backlog and ADRs0002–0008 before code changes |
| A02 | PASS for behavior stories | Per-slice real RED/GREEN/refactor logs; independent regressions; plain prose uses build/browser review |
| A03 | PASS | Fresh generated repo locked install, outside-source imports and full make verify |
| A04 | PASS | Manifest/version/duplicate/schema/config/graph negative cases |
| A05 | PASS | Actual Pydantic AI TestModel calls registered typed tool; live inference denied by default |
| A06 | PASS | Bounded concurrency/steps/requests/tokens/time, failure/cancel/recovery/checkpoints/idempotency tests |
| A07 | PASS | Actual owned stdio and local Streamable HTTP MCP sessions, authentication and shutdown |
| A08 | PASS | Default deny, namespace/schema drift, connection failure and expensive-schema rejection |
| A09 | PASS | Capability-specific synthetic platform/data/event adapters and generated integration behavior |
| A10 | PASS configuration; LIVE NOT RUN | Named local/hosted profiles, explicit provider factory, no credential fallback; no live quality claim |
| A11 | PASS | Shared API/CLI fixture task → cited schema-valid JSON + real external source/report files |
| A12 | PASS | URL/DNS/redirect/robots/bytes/deadline guards, injection/data and permission controls |
| A13 | PASS | Shared pure document extraction/verification and snapshot comparison, plus actual CLI compositions |
| A14 | PASS | Five executable generators; typed tests, strict tools and docs pass in temporary projects |
| A15 | PASS locally; REMOTE NOT RUN | Credential-free default suite, sanitized ambient settings, disabled live models; CI candidate configured |
| A16 | PASS locally | Audit/Bandit/Gitleaks hooks/actionlint/Trivy/SBOM, redacted errors and permission/schema tests |
| A17 | PASS | Deterministic offline13-capability catalog, schema-valid examples, API/CLI help/graphs; strict Sphinx |
| A18 | PASS | Actual non-root immutable local image, health/readiness and fixture startup |
| A19 | PASS | SQLite fresh/N-1/preflight/backup plus3 actual PostgreSQL checks |
| A20 | PASS disposable local; LIVE UNCONFIGURED | Owned loopback Compose deploy, digest and readiness; no production target |
| A21 | PASS | Failed readiness → schema-compatible prior-image rollback, retained state/backup, owned cleanup |
| A22 | PASS local; REMOTE SETUP MANUAL | Safe init/reset/substitution, fresh project smoke and update guide; GitHub settings not inherited/enabled |
| A23 | PASS candidate guidance | Shared TDD coding skills, Claude adapters, accurate ontology/root/folder guides and make verify |
| A24 | PASS for local integration | Independent agent reviews/retests and explicit user approval of the exact protected diff; see evidence/protected-approval.md |

All required local acceptance checks pass. The user approved the protected changes
and AGENTS.md changes for local commit/integration. Public release, remote CI and
production deployment are not claimed. The workspace integration record identifies
implementation e91d91572f537e7ae81cd2d4024e64bf8261a2df and the successful
installation-sensitive checks after its completed fast-forward.
