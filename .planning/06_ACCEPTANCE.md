# Release acceptance and evidence matrix

All criteria must be verified against actual repository behavior. Status starts NOT RUN. Mark PASS only with evidence; FAIL/BLOCKED/SKIPPED require explanation. Optional live checks cannot substitute for required deterministic checks.

| ID | Required evidence |
|---|---|
| A01 | Audit with file/line references, baseline, gap analysis and ADRs |
| A02 | Every new behavior has test-first red/green/refactor record |
| A03 | Clean generated repo bootstraps, installs package, passes verification |
| A04 | Invalid/duplicate capability manifests and malformed workflow rejected |
| A05 | Typed agent executes a registered tool via deterministic Pydantic AI model |
| A06 | Workflow state, budgets, bounded concurrency, failure and resume tested |
| A07 | Real local stdio and Streamable HTTP MCP sessions discover/invoke synthetic tools and close |
| A08 | MCP namespace collision, denied calls, schema changes and connection failure handled |
| A09 | New synthetic platform/data adapter registers without runtime changes; no actual domain connectors |
| A10 | Local/hosted model selection configurable; optional live evidence reported separately |
| A11 | Website fixture + objective yields schema-valid cited report and persisted run |
| A12 | Untrusted web content cannot grant tools or override policies; unsafe destinations rejected |
| A13 | Document analysis and snapshot comparison reuse common skills |
| A14 | Generated tool/skill/workflow/integration scaffolds pass tests/docs |
| A15 | CI runs deterministic tests without external credentials |
| A16 | Security scans, action validation, secret redaction and permission checks pass |
| A17 | Sphinx generates capability/schema/API/CLI references offline with no warnings |
| A18 | Container image runs non-root; readiness and smoke tests pass |
| A19 | Fresh/prior DB migrations verified; failure blocks unsafe deployment |
| A20 | Staging deployment procedure tested in disposable environment; configured live deployment status explicit |
| A21 | Controlled rollback/recovery and failure cleanup tested; no unrelated resources removed |
| A22 | GitHub template initialization and downstream update instructions tested/documented |
| A23 | Coding agent guides enforce TDD, existing repo conventions and verify command |
| A24 | Product/architecture/security/QA/docs review passes recorded; limitations disclosed |

## Release decision
Product lead compares actual evidence to release scope and these criteria. Any failed applicable required criterion blocks release. External environment setup may be documented as a deployment prerequisite, but never claim live deployment or remote ruleset enforcement without evidence. Report changes, known gaps, test and evaluation outcomes, risks, rollback and next steps.
