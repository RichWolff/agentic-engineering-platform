# R4 research evidence (in progress)

Owner: root implementation; original input plan .planning/.

- Native skill tests first failed collection for absent app/contracts/research.py
  (exit2), then five passed. A separate relevance regression failed because an
  unrelated document's statement was included; filtering nonmatching lexical
  evidence made that test pass. This is lexical matching, not semantic accuracy.
- Actual evidence-agent tests first failed for missing app/agents/research.py
  (exit2). After implementation, the real Pydantic AI TestModel executed the
  registered research__collect tool once and returned typed quotes; model-double
  requests=2. Unsupported FunctionModel claims failed deterministic verification.
- The no-live-model guard test first reached intercepted SDK HTTP and failed
  (exit1; all transports intercepted, no actual network/billing). Adding the
  default autouse ALLOW_MODEL_REQUESTS=False fixture made it pass before HTTP.
- Workflow e2e tests are currently RED for missing app/workflows/research.py;
  no end-to-end report, API, CLI or artifact success is claimed yet.
- Raw red logs are disposable /tmp/agent-research-skills-red.log and
  /tmp/agent-offline-default-red.log. Final green/review evidence follows.

## Integrated workflow and HTTP adapter

The fixed five-step workflow now checkpoints plan → bounded crawl → typed SDK
extraction → exact-quote verification → report. It finalizes typed source/report
artifact references only after all steps succeed. Three end-to-end fixture tests
passed, including idempotent replay and prompt injection treated as data.

HTTP adapter RED: `/tmp/agent-research-api-red.log` records three failures:
`create_app` lacked service injection and `/research` returned 404. GREEN: these
three tests then passed against real SQLite and external artifact files.
Readiness RED: deleting the configured database still returned 200
(`/tmp/agent-api-ready-red.log`); readiness now checks the schema while liveness
remains independent. Errors omit raw request/secret values and include generated
trace IDs. This is a local single-operator API; it does not implement user auth.

## Operator CLI and explicit composition

RED `/tmp/agent-cli-red.log`: three acceptance tests failed because workflow,
run inspection, and migration commands were absent. GREEN verifies a packaged
CLI fixture run, persisted artifact references, safe private-URL rejection,
migration head and supplied-document analysis. RED `/tmp/agent-mcp-cli-red.log`
showed no MCP command; GREEN exercises actual synthetic stdio discovery, denied
unapproved invocation and approved schema-pinned invocation. CLI normalization
maps the transport's `unapproved` category to application `permission_denied`.

RED `/tmp/agent-app-config-red.log` showed the missing TOML composition module.
GREEN loads named profiles without contacting providers and exercises actual
approved MCP URL discovery. Config contains environment variable names, never
inline credentials. Native fetch policy still checks every discovered URL.
RED `/tmp/agent-resume-config-red.log` showed an interrupted run could resume
under different fixture/live settings. GREEN rejects selection drift before
recovering. The snapshot includes workflow/version/budgets and nonsecret
provider/profile and approved search identities; keys are excluded.

## Independent review follow-ups

Security review found CLI resume could not accept the original configuration
file. Root RED `test_resume_accepts_the_same_explicit_configuration` reproduced
`No such option: --config`; root GREEN accepts and replays the compatible run.
Architecture review found optional discovery happened before crawler cleanup.
Root RED `test_discovery_failure_always_closes_fetcher[False/True]` demonstrated
both error and cancellation leaked the owned adapter. Moving discovery inside
the cleanup boundary made both pass. Combined focused CLI/cleanup suite: 6 pass.
Independent retest is requested against the resulting commit.

Integrated pre-generator regression: 297 deterministic tests pass, 5 explicit
Docker/PostgreSQL cases deselected; combined app coverage 89.96%. Strict mypy
passes 117 source files after enabling normal explicit namespace package bases
for multiple pytest conftest modules and including deploy source; no exclusions
were added. Final broader evidence supersedes these intermediate counts.

## Final composition/security review

Independent reviews found and root reproduced these additional RED cases:
profile-only TOML did not enable research report storage; native CLI inherited
that failure; operational inspection selected the wrong state; ambient service
variables could migrate a dataset during default tests; fixture AppSettings
still read incomplete live state; model credential errors blocked unrelated
state inspection; and MCP search snapshots omitted endpoint/connection policy.
Corresponding tests now cover exact sample composition, explicit-disabled
preservation, custom-state migration/inspection, a nested ambient-environment
probe using disposable state, fixture isolation, state-only settings loading,
and a canonical nonsecret MCP config hash. Resolved at f07a601 / 026c352 and
independently retested by security/architecture reviewers. Doctor unknown-profile
RED (exit1) is separately normalized to safe invalid_configuration exit2.

The reference/command adapter RED log is
`/tmp/agent-reference-cli-red.log`; GREEN verifies deterministic complete CLI,
OpenAPI, catalog/schema/graph files, HTTP capability inspection, executable source
generation and overwrite rejection. Schedule CLI RED lacked the schedule command;
GREEN verifies explicit enablement, persisted change results and same-bucket replay.
`/tmp/agent-generated-smoke-red.log` records the missing downstream verification
module; focused GREEN confirms initialization, first-error stop and no overwrite.
Actual fresh-project verification is recorded separately after final integration.
