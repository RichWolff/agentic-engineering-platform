# R5 measured research evaluation and security handoff

Owner: delegated independent security/QA agent and runtime-evaluation author.
Baseline `495459b` in isolated `feature/research-evaluations`. Owned changes:
`evals/runtime.py`, bundled synthetic dataset, evals README, unique research
adversarial/evaluator tests and local README, `docs/application/security.md`,
`docs/application/operations.md`, and this evidence. Root owns entry-point wiring,
main navigation, configuration/runtime fixes and final integrated verification.
No paid models, public website requests, production data or remote mutation used.

## Independent root-runtime QA

Reviewed research/API/config/CLI authored by the root, not this reviewer.

| Finding | Baseline evidence and genuine RED | Fix/retest |
| --- | --- | --- |
| Medium: CLI profile recovery cannot supply original config | `495459b:app/commands/runs.py`, resume/cancel lack `--config` and recompose defaults. `/tmp/agent-research-profile-resume-red.py` creates a disposable completed run and calls compatible resume with config; actual exit2 `No such option: --config`. | Author fix `f07a601`; identical independent probe returns exit0. Additional real named openai-compatible profile + trusted fixture fetcher, live SDK calls disabled, native extraction: CLI config replay returns same run/artifact without network. |
| Medium: default checks inherit ambient application state | `495459b:tests/conftest.py:8` disables inference only. Existing `test_unconfigured_execution_is_explicit_without_breaking_health` run under disposable `AGENT_STATE_ROOT`/fixture env failed expected503/actual409 and created/migrated ambient SQLite state. | `f07a601` clears application/provider prefixes in default test harness. Independent exact-SHA existing test passes; ambient database is absent after execution. |
| Medium: fixture service still validates live database environment | `495459b:app/workflows/research.py`, fixture AppSettings omitted explicit `state`, invoking env-sensitive default factory. With `SCAFFOLD_STATE_ENABLED=true` and destination fields absent, actual fixture construction raised ValidationError. | `f07a601` supplies all fixture state fields explicitly. Independent same-env probe successfully creates ready disposable fixture state. |

Follow-up findings reported to the author, then fixed in
`026c3521c8562216fbf8b635a3577b15aa80302d` and independently retested:

- `f07a601`: `runs inspect/list` now unconditionally load full model settings to
  access state. A disposable existing fixture run cannot be inspected with a
  missing hosted model key in ambient environment (exit2 invalid_request).
  Fixed with state-only configuration loading. Independent actual CLI inspect,
  list and migrate now all return exit0 with the hosted provider key absent;
  doctor remains a comprehensive configuration diagnostic.
- `f07a601:app/integrations/mcp/search.py:61`: search snapshot omits endpoint,
  transport, admin profile, allowed-host authority and limits. Two approved
  server configs for different hosts produce identical recovery snapshots.
  Pure config assertion requiring different snapshots fails, with no connection.
  Fixed with a canonical nonsecret configuration fingerprint, excluding resolved
  token values. Independent snapshot comparison now differs for changed endpoint/
  allowed-host authority, without exposing the endpoint string. All five root QA
  findings are resolved in the independently checked scopes.

No independent human final-SHA approval is implied by this agent's review.

## Evaluation behavior and actual TDD

The evaluator executes eleven controls against actual workflow/SDK/policy code:
supported evidence, missing evidence, conflicting sources, injected instructions,
deduplication, byte budgets, SSRF, denied tool permission, invented citation,
invalid structured output and model-request budget. Expected negatives pass only
on their specific observed rejection, not arbitrary exceptions.

- RED: `uv run pytest tests/research/test_runtime_evaluation.py --no-cov -q`
  failed collection with `ModuleNotFoundError: evals.runtime` before implementation.
- GREEN: implemented typed `run_suite(Path) -> EvalSummary`, then the initial
  three end-to-end evaluator contract tests passed.
- Additional grader RED: appended an invented uncited source reference to a real
  report; all grader criteria incorrectly passed. Fixed source-identity/metadata
  validation, then that same negative control passed. No runtime failure was
  suppressed or expectation weakened.
- Refactor: shared supported-claim counting and read-back verification of actual
  saved source/report bytes, preserving observed metrics rather than relying on
  report declarations alone. Eight provenance-corruption cases now cover invented
  claim/source identity, quote, paraphrase, hash, URL, duplicate source, missing
  artifact and extra invented source reference.
- Four app-level adversarial characterization tests verify out-of-scope/private
  optional search results, sanitized search failure, scoped sitemap discovery and
  visible page-budget omissions. Existing behavior passed these tests; no false
  RED chronology is claimed for characterization coverage.

Standalone measured result: **11/11 controls pass**, **6 claims checked**,
**citation precision 1.0**, **15 actual SDK TestModel requests**, **8 evidence tool
calls**, 555.94ms observed diagnostic duration. Source/report bytes and external
references match actual checkpoints. Full JSON evidence artifact:
`/tmp/agent-runtime-eval-evidence-gm99107o/5d28a909-c22b-4de8-8e32-10deac01326b/evaluation/artifacts/3d06ab15-8c52-4145-bf25-34712af15a12`.

Timings and artifact UUIDs vary. This measures deterministic control behavior,
not live-model accuracy, truth/entailment, semantic contradiction resolution or
resistance to every injection. A source instruction may remain quoted data.

## Verification

- `uv run pytest tests/research/test_runtime_evaluation.py --cov=evals.runtime
  --cov-report=term-missing --cov-fail-under=90 -q`: **11 passed**, evaluator
  **96.91% combined line/branch coverage**, 164/166 executable lines covered.
- Focused research + evaluator checks: **28 passed**. Research workflow combined
  coverage improves from the parent's observed 72% to **80%** before root's
  additional lifecycle/CLI coverage.
- Full baseline-integrated application regression: `uv run pytest --cov=app
  --cov-report=term-missing -q`: **312 passed, 5 explicitly deselected**,
  **90.56% combined app coverage**.
- Standard root mypy at baseline hit known duplicate `conftest` namespace modules.
  Parent independently added normal namespace-package configuration. Equivalent
  `uv run mypy --explicit-package-bases` passes **117 source files**; scoped strict
  mypy for new modules/tests also passes. No exclusions or error suppression added.
- Ruff, Black and Bandit medium/high over app/deploy/evals pass.
- Existing local HTTP service smoke and declared-handoff suite pass.
- Strict Sphinx build initially exposed missing published README targets; links
  were corrected to generated canonical folder guides. Final build passes.
  Pages carry `orphan` metadata until root adds main navigation; no mandatory
  structure/site validator was added.

## Browser evidence and documentation

Built both new pages and inspected Mermaid rendering in headless Chromium at
**1440px and 390px**. Actual screenshots inspected: desktop diagrams, phone left
and right edges. All words fit node shapes, labels/arrows do not overlap, desktop
uses natural diagram sizing, narrow diagrams scroll horizontally and the page
has no horizontal overflow. No global font sizes were changed.

Screenshots and checks: `/tmp/agent-research-visual/`; browser report
`/tmp/agent-research-visual/results.json`. Security documents trusted code vs
untrusted objectives/pages/models/MCP, native connection-time DNS pinning,
separate MCP authority, provider data boundaries, external state/artifacts,
fixed error behavior and explicit limitations. Operations provides a working
fixture-first journey, inspection, HTTP startup, storage map, model/config,
migrations/cancellation/recovery, diagnosis and owned local deployment/rollback.

Root must wire `python -m evals` to runtime controls and rerun final combined
checks after integrating this slice and its own QA fixes. No live deployment,
registry publication, remote security settings or human approval is claimed.
