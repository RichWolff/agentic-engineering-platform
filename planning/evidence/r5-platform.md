# R5 local delivery, CI hardening, and independent QA

Owner: security/platform implementation agent. Baseline: `3b45375` in isolated
`feature/platform-hardening`. Scope: `deploy/**`, `tests/deploy/**`, Dockerfile,
Compose and workflow examples, this evidence. No registry push, remote settings,
production target, or external deployment was executed.

## Independent review findings and resolution

These findings reviewed code authored by other agents, before this agent authored
its platform slice. This is evidence review, not independent human approval.

| Finding | Original source evidence | Actual reproduction | Resolution and independent retest |
| --- | --- | --- | --- |
| High: direct SQLite URL follows symlink into checkout | `3b45375:app/persistence/repository.py:78`, blob `ce33559de84c8a6b092310f099b6badf8bb30e39` | Disposable symlink under `/tmp` wrote database inside a disposable checkout; `SYMLINK_BYPASS_DATABASE_WRITTEN_IN_CHECKOUT True` | Author fix `f415e59`, subsequent `0ee7994`; same probe rejects `invalid_config`. Final repository blob `5f646e37d31dc754ec23a4179627b3b309cfa0ba`. |
| Medium: run succeeds while a declared step is queued | Same original repository blob, line 394 | Disposable run finished with `succeeded queued` | Same author fix; probe now rejects `invalid_state`, regression for unfinished steps passes. |
| Medium: canonical schema drops real property/literal names `title` | `3b45375:app/runtime/registry.py:16`, blob `47d409cfa2aa8d063e4ccd16aeed0e5795d20440` | `properties.title.type` string/integer compared equal | Same author fix; independent comparison distinguishes them. Final registry blob `de348ea0b3d3181a7502efffaa759e68980fcdd8`. |
| Medium: valid MCP property named `type` rejected as schema | `e92d2c2:app/integrations/mcp/client.py:59`, blob `16ebda43846a59bd7da1a92e1f7265d5487ae91d` | Valid object schema with property `type` rejected `invalid_output` | Author fix `4bd69ea`; own schema with properties `type` and `pattern`, plus literal JSON keys, is accepted/validated. |
| High: untrusted regex blocks synchronous MCP validation outside timeout | Same original MCP blob, lines 80/335 | `(a+)+$` with 21-byte near-match took 0.1543 seconds synchronously; larger data grows worse | Same author fix rejects unsafe actual schema keywords and bounds expansion/input complexity. Independent probe rejects pattern with `invalid_output` in 17 microseconds. Final client blob `892ae8ef63091561e8de1f501b9f550de4cee2e4`. |

Independent commands on exact final author SHAs:

- Runtime `0ee7994c734aef3ed0ff4573f3efdf667eb9cc35`:
  `uv run --no-sync pytest tests/persistence tests/runtime -m 'not postgresql' --no-cov -q`
  — **37 passed, 2 deselected**.
- Same runtime SHA:
  `uv run --no-sync pytest tests/persistence/test_postgresql.py -m postgresql --no-cov -q`
  — **2 passed**, actual uniquely owned PostgreSQL containers, fresh/prior upgrade.
- MCP `4bd69eae6d45a70b2d481473dc8c474a6cc6705b`:
  `uv run --no-sync pytest tests/integrations -m 'not container and not postgresql' --no-cov -q`
  — **55 passed**, including actual local stdio/HTTP synthetic protocols.

An earlier runtime full-test attempt at `f415e59` used file names being renamed by
the author and exited 4 (missing paths); it is not counted as a test pass. The
exact stable-SHA rerun above supersedes it. No known finding remains unresolved
in these review scopes. Independent human final-SHA review remains separate.

## Actual red, green, and refactor evidence

1. The local deployment contract/preflight suite verifies fresh/prior SQLite
   backup/migration, ownership, process locking and rollback behavior.
   One synthetic rollback test initially lacked a prior deployment; its setup was
   corrected by creating two deployments, without weakening compatibility checks.
2. `uv run pytest tests/deploy/test_image.py -m container --no-cov -q` built the
   actual baseline image and failed its image contract: missing owned external
   state/backup directories, optional provider SDKs and deployment helper module.
   Dockerfile changes then made the same actual image test pass.
3. `uv run pytest tests/deploy/test_ci.py --no-cov -q` failed three checks for
   mutable action references, missing PR concurrency/deadlines and missing Pages
   deadline. Immutable official pins, concurrency and timeouts made them pass.
   The optional publication test separately failed for the missing workflow, then
   passed after the strictly opt-in workflow was implemented.
4. Three new adversarial controller tests failed against the first implementation:
   forged record owner was accepted, a null Docker label object raised an
   AttributeError, and unknown state following failed migration did not stop the
   owned app. UUID verification, safe label parsing and explicit recovery handling
   made all three tests pass.
5. A migration-container privilege test failed for missing read-only/UID/capability
   flags. Fixed helper invocation now sets UID10001, read-only root, dropped
   capabilities, no-new-privileges, no network and a process count limit. The same
   test passes; actual Docker verification was repeated after the change.
6. Refactoring removed an untyped helper lambda and closed SQLite connections
   explicitly. Bandit medium findings in generic urllib probe and temporary path
   configuration were fixed with a fixed-host HTTPConnection probe and private
   UID-owned `/run/agent` temporary filesystem. No Bandit findings are suppressed.

The deterministic suite covers local/remote target refusal, malformed metadata,
corrupt/divergent/unrelated SQLite, safe CLI exits, nonexistent configuration,
readiness failure, exact compatible rollback, owner collision, symlinks and
process locking. `uv run --no-sync pytest tests/deploy -m 'not container'
--cov=deploy --cov-report=term-missing --cov-fail-under=0 -q`:
**42 passed, 2 deselected**, 338/371 executable lines covered (91.1% line coverage),
89% combined line/branch coverage. The normal application coverage gate remains
unchanged; this explicit report measures the optional deployment code separately.

## Real owned local Docker exercise

`uv run --no-sync pytest tests/deploy -m container --no-cov -q` exercises:

- non-root image, writable owned external state/backup roots, optional OpenAI and
  Anthropic SDK availability, deployment helper importability;
- fresh local deployment by actual image ID, no pulls, loopback port, health and
  readiness, actual SQLite migrations;
- persistent marker in state volume, candidate with real HTTP503 readiness,
  consistent backup before update, failed startup and compatible prior-image
  rollback, retained marker/backup and failure diagnostics;
- stop preserves user volumes/images; only the test fixture then deletes its own
  UUID-verified test volumes and unique tags. No blanket prune/delete is used.

First full actual run: **2 passed in 94.13 seconds**. Final run after helper
privilege changes: **2 passed, 37 deselected in 78.03 seconds**. Additional pure
negative-case tests added during that run were separately verified above.

## CI and supply-chain validation

- Existing seven check IDs and `quality-gate` retained. Added actual container,
  migration and fresh-generated-project jobs feed the gate.
- Read-only PR token, bounded jobs/concurrency, official immutable action commits.
- Bandit medium/high, Gitleaks, pip-audit, Trivy vulnerability/secret/configuration
  scan, checksum-pinned actionlint, dependency CycloneDX SBOM artifact.
- Manual/main/`ENABLE_IMAGE_PUBLISH`/protected-environment opt-in GHCR workflow:
  source verification, candidate SBOM/provenance, tests of exact image digest,
  then unique verified promotion. No live target or workflow execution claimed.
- Official action references were resolved through GitHub's official repositories;
  Docker base/profile multiarch digests resolved through registry manifests.
- `actionlint` v1.7.12 checksum
  `8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8` verified locally;
  workflow validation passes.
- Actual official Trivy v0.76.2 checksum
  `bc0fc726e017b8927a62b2d3531d7a84ee01769daf5c99ed866dced54089fdbf`
  verified locally. `trivy fs --config deploy/trivy.yaml --scanners
  vuln,secret,misconfig --severity HIGH,CRITICAL --exit-code 1` passes: uv.lock and
  Dockerfile clean. This filesystem scan does not claim an OS image scan.
- `uv run --no-sync pip-audit --local --skip-editable --format cyclonedx-json
  --output /tmp/agent-platform-dependency-sbom.json`: no known vulnerabilities.

## Verification limits and handoff

Scoped strict mypy, Ruff, Black, Bandit medium/high, required pre-commit hooks,
strict Sphinx, actual local service smoke and offline evaluations pass. No UI
layout or Mermaid rendering changed in this slice. Folder README HTML is built;
no new browser visual review is claimed.

Full baseline pytest/root mypy hit the already identified duplicate
`test_repository`/`test_settings` basenames in `3b45375`. Author fix `0ee7994`
renames those modules; independent exact-SHA tests above pass. The root must rerun
full integrated verification after cherry-picking this slice with that fix; no
config suppression or unrelated test changes were made in this branch.

The root owns generated-project smoke command/CLI integration and final combined
app verification. Generated-project CI currently runs init, locked sync, make
verify and real container suite; replace it with the canonical smoke script when
that script is ready. No GitHub branch protection/template/environment settings
were changed. An owner must configure remote protections, backup export/retention
and a real deployment target. Application rollback is conservatively exact-schema
only; database restore/downgrade is never automatic and requires an operator's
rehearsed recovery into new isolated storage.
