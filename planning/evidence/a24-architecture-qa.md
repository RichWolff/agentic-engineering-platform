# A24 independent architecture, research/API and developer-journey QA

Reviewer: architecture_audit (author of runtime/schedule slices; independent of
root-authored research/API/configuration/docs changes reviewed here). This is
technical review evidence, not independent human approval or self-approval of
runtime/schedule implementation. Root retains ownership of final integration,
security/policy review and release authorization.

Review checkout: /tmp/agent-scheduled-research. Parent research/config snapshot
495459b was integrated as 82d4327; parent cleanup/recovery fix 282cf6c was
integrated as 505cae3. The latter cherry-pick used the parent CI file when the
old worktree baseline produced a CI conflict; no new CI design was authored.
Parent confirmed schedule b03967f/f653b57 integrated in 9a652b2. New root
README/docs review was read-only in /tmp/agent-application-v1; those files were
uncommitted during review, so this is not a final-SHA docs approval.

## Architecture and boundaries checked

- Kept app/ as the owned application package. HTTP and CLI adapt the same
  ResearchService; the generic step helper imports no research-domain behavior.
- Pydantic contracts validate cross-component inputs and persisted outputs;
  SDK-native tools/model usage limits remain in Pydantic AI. No workflow DSL,
  automatic background scheduler or new provider abstraction was added.
- Operational run/step checkpoints remain separate from completed JSON history
  and opaque external artifacts. Source identity/hash changes are different
  from semantic changes or proven truth. Exact quote checks do not establish
  live-model quality or independent source truth.
- Registry grants, MCP schema approvals and guarded native retrieval are actual
  runtime boundaries; development instructions and passing evals are not tool
  grants, authorization or independent review. HTTP remains single-operator,
  requiring a deployment authentication/authorization perimeter.
- Readiness inspects configured state; it does not certify provider availability.
  Cancellation affects owned work, and stopped-worker recovery remains explicit.
  Artifact effects and SQL checkpoints do not imply distributed exactly-once
  behavior. Operators own retention, backup and deletion.

## Finding 1: discovery failure leaked owned fetcher — fixed/retested

Actual original RED: `uv run pytest /tmp/test_r5_research_resource_qa.py -q`
failed `assert fetcher.closed` against parent 495459b. _retrieve created a
managed fetcher and awaited optional search before entering its try/finally.
A discovery failure/cancellation therefore bypassed cleanup. Original output:
/tmp/r5-research-resource-red.log. Reported to root before any correction.

Root-authored fix 282cf6c moves discovery setup under resource ownership and adds
failure/cancellation tests. Independent retest after integrating 505cae3:

```sh
uv run pytest /tmp/test_r5_research_resource_qa.py \
  tests/research/test_resource_cleanup.py \
  tests/engineering/test_research_cli.py -q
```

Result: 7 passed in 1.07 seconds, including the exact formerly failing probe.
Output: /tmp/a24-cleanup-recovery-qa.log. Root CLI recovery now accepts --config;
fixture-mode flag parsing alone is not proof that live configuration is reused.
The separate real configured-service probe below checks that distinction.

## Four deeper probes — passed

`uv run pytest /tmp/test_a24_research_deep_qa.py -q` → 4 passed in 2.59 seconds;
output /tmp/a24-deep-qa.log. These are standalone disposable QA probes; they
perform no public website/model calls and do not add a new shipping validator.

1. **Actual nonfixture configured CLI recovery.** Create a native research run
   using a TOML file with a custom SQLite state project and separate external
   artifact namespace, substituting only the network port with FixtureTransport.
   `runs resume --config FILE` returns the original result. Omitting that file
   fails, demonstrating the custom configuration was actually needed/read.
2. **Finalization crash window.** Force repository.finish to fail after all
   research step checkpoints and artifact files exist. State remains running;
   explicit resume reuses checkpoints, succeeds and does not add/rewrite files.
3. **Owned active cancellation.** Hold a managed fetcher at an async wait,
   cancel the owned run, assert the task and durable state are cancelled and
   the fetcher closes, then restore the fixture and explicitly resume to success.
4. **Artifact failures.** Delete a saved report artifact and verify HTTP 404;
   replace its UUID file with a symlink and verify HTTP 422. Responses contain
   neither external filesystem paths nor private file content.

## Finding 2: native CLI / profile-only example composition — RED, root fixing

New developer guide recommends config/application.example.toml, which declares
model profiles without artifact configuration. Factory composition of that
sample fails `ValueError: report artifact storage must be enabled` because
passed AppSettings defaults disable artifacts. More broadly, workflow.run
always passes load_settings(None) for nonfixture execution, so the documented
native command fails before reaching the injected retrieval port. The same
composition pattern affects nonfixture recovery/cancel/schedule adapters.

Actual RED command:
`uv run pytest /tmp/test_a24_documented_config_qa.py -q` →2 failed. One test
loads the actual new example file, the other invokes the real native CLI and
substitutes only its network retrieval dependency. CLI exits 2 invalid_request
instead of producing its native cited report. Output: /tmp/a24-config-red.log.

Root reports a fix and six local green regressions; independent retest is pending
its provided SHA. Preserve explicit storage-disable intent while supplying
research defaults from the chosen state root for unspecified fields. Do not
claim this finding closed until its original two probes independently pass.

## Developer/docs journey review

The new README improves first-task completion: an offline cited outcome, expected
JSON evidence, explicit state location, next-task table and readable folder map.
The ontology distinguishes application vs coding agents/skills, capability
permissions, state/history/curated memory, artifacts and operator ownership.
New diagrams use short labels, vertical data flow and separate subgraphs.

Priority suggestions sent to root:

- P1: fix the native/config composition defect above; it blocks progression from
  the offline example to configured native/model research.
- P2: promote an offline-example home card. docs/index.rst:12 originally linked
  the primary card to the older health-only project creation flow; update that
  flow to the actual agentctl init journey.
- P2: route the Operate-service card (originally docs/index.rst:30) to the new
  application runbook, retaining the core service runbook as a secondary link.
- P2: use `uv run agentctl` consistently in copyable commands; quickstart lines 15,
  57 and 58 originally used bare agentctl although onboarding never activates a
  virtual environment.
- P2 ops limitation: runs inspect/list and migrate currently use only the default
  root/research/state.sqlite3 via open_repository; they have no --config and do
  not select alternate configured state projects/PostgreSQL. HTTP inspection
  uses the actual configured service. Document the CLI limitation or supply the
  same explicit configuration path before promising generic CLI inspection.

Root is updating home cards/commands and authoring application operations/security
pages; pending file links are not treated as final defects. Reviewed source
snapshots: README d7a408b, docs/index.rst 2b11ed9, ontology b26a901,
quickstart adcb242, configuration 4b45261 (Git blob prefixes at evidence capture).
No rendered desktop/narrow browser inspection has been performed by this
reviewer. A strict docs build is not visual evidence; diagram clipping, label
readability and navigation must still be checked on the final rendered snapshot.

## Independent fix retest and updated source review

Finding 2 and the configured-state CLI limitation are now closed by technical
retest of parent f07a601 (local b84f2c4), with its catalog dependency 77a970d
(local 58040d7). No fix was authored by this reviewer. Root composes unspecified
research stores from the explicit state root while preserving an explicitly
disabled artifact store. Operator commands accept --config and select the
matching state backend/project.

Actual independent retest:

```sh
uv run pytest /tmp/test_a24_documented_config_qa.py \
  /tmp/test_a24_research_deep_qa.py /tmp/test_r5_research_resource_qa.py \
  tests/engineering/test_application_config.py \
  tests/engineering/test_research_cli.py \
  tests/engineering/test_reference_commands.py \
  tests/engineering/test_schedule_cli.py tests/research/test_resource_cleanup.py -q
```

Result: 22 passed in 5.83 seconds; output /tmp/a24-config-final-retest.log. Both
originally failing config/native CLI probes pass, not merely new tests mirroring
the correction. Explicit-disabled artifact behavior is also covered. Added
independent populated custom-state inspect/list assertions return the original
run through the same --config path. The original probes rerun separately:
7 passed in 3.95 seconds (output /tmp/a24-original-probes-final.log).

Read-only source recheck confirms root home cards now target application/quickstart
and application/operations; quickstart commands consistently use uv run, and
project creation introduces agentctl init. Application operations/security docs
and rendered desktop/narrow visual verification remain root-owned work. No
rendered-browser claim or final-SHA human approval is made by this evidence.
