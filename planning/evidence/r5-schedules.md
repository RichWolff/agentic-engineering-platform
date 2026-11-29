# R5.4 manual schedule ticks and independent research QA

Owner: architecture_audit, branch feature/scheduled-research, isolated worktree
/tmp/agent-scheduled-research. Baseline 8713095; parent 495459b integrated for its
public ResearchService.configuration_snapshot(request). Paths: schedule
contracts/workflow/tests, approved persistence latest-query extension and tests,
local READMEs, this evidence. Parent owns CLI wiring and broader docs.

## Actual red/green

- `uv run pytest tests/schedules/test_schedule_ticks.py -q`: collection failed
  because app.contracts.schedules did not exist (1 collection error). Actual
  output /tmp/r5-schedules-red.log. Added typed opt-in contracts and manual tick.
- `uv run pytest tests/persistence/test_run_repository.py -k latest_queries -q`:
  failed AttributeError RunRepository.latest (1 failed/15 deselected), then
  passed after SQL-filtered latest/latest_successful implementation. Actual
  red output /tmp/r5-query-red.log.
- Interim schedule implementation depended on the agreed parent helper before
  it was integrated: 9 failed/8 passed, all missing configuration_snapshot.
  After parent 495459b integration, schedule+persistence tests 33 passed.
- `uv run pytest tests/schedules tests/persistence/test_run_repository.py
  tests/research tests/api/test_research.py -q --cov=app.workflows.schedules
  --cov=app.contracts.schedules --cov-report=term-missing --cov-fail-under=90`:
  54 passed in 3.57 seconds; new schedule contract/workflow combined coverage 94.51%.
  This exercises actual offline SDK fixtures, SQLite checkpoints and source/report
  artifacts, plus schedule cancellation, safe failures and config drift.
- Strict mypy: no issues in112 source files. Initial test dict unpacking types
  were corrected; no suppressions added. Formatting passes with local worker
  support. Full final checks recorded below when complete.

## Implemented limits and persistence

ScheduleSpec defaults disabled, interval 60..604800 seconds, bounded
ResearchRequest, explicit ID/version. A caller invokes async tick(spec,service,
clock=aware_clock). No daemon or external notifications. Exact successful bucket
replay returns the original typed persisted result and original artifact refs;
active/failed/cancelled duplicates reject and cannot steal or retry writes.

Exact ScheduleSpec and nonsecret research selection/budgets are snapshots;
changed config on the same schedule version rejects SCHEMA_DRIFT. Bumping the
spec version deliberately resets the hash-comparison baseline. SQL filtered
latest queries avoid an arbitrary 1000-row retention boundary. Source hashes
identify added/removed/changed stable source IDs from the most recent successful
same-ID/version tick; failures and other schedules are excluded.

Single-operator filesystem/DB coordination is explicit. There is no claim of
multi-worker ordering, automatic stopped-run recovery, or distributed
exactly-once effects. Existing schema revisions/legacy completed history and
artifact contents are preserved. Rollback stops invoking ticks and retains
existing records; no destructive downgrade or deletion is performed.

## Independent root research review

Source review plus the 54-test offline research/API/schedule regression above
found a concrete cleanup regression: optional search ran before _retrieve's
try/finally, so a search error/cancellation leaked the already-created managed
fetcher. Standalone real RED test /tmp/test_r5_research_resource_qa.py fails
`assert fetcher.closed`; log /tmp/r5-research-resource-red.log. Reported to root
for its owned research.py correction; this branch has not changed that file.
Review is technical evidence, not independent human approval.

No UI, Mermaid, or browser behavior changed in this slice; browser visual review
was not performed. No external provider, public website, deployment or
notification was invoked. Parent owns shared CLI/README/docs integration.

## Portability hardening and final checks

A post-implementation boundary regression failed before the fix:
`uv run pytest tests/schedules/test_schedule_ticks.py -k identity_fits -q`
reported owner length 170 > PostgreSQL's String128. The schedule namespace now
uses `schedule:` plus SHA256(id:version), preserving full ID/version in typed
configuration/results; versions are bounded to 64 characters. The same regression
then passed. Actual RED log: /tmp/r5-owner-red.log.

Real PostgreSQL verification, using the existing digest-pinned, uniquely labelled
disposable fixture and no shared database/container:
`uv run pytest tests/persistence/test_postgresql.py -m postgresql -q` → 3 passed
in 17.08 seconds, including a real schedule with max-length identity, replay,
source comparison and saved artifacts. Owned-container label query was empty
after cleanup. Legacy migration tests remain unchanged and green.

Final behavior checks with the hash fix: `uv run pytest --cov=app` → 278 passed,
4 explicitly marked container/PostgreSQL cases deselected, combined coverage
90.22%. Default tests require no public websites or model credentials. Strict
mypy: 112 sources passes. Locked sync reports 136 resolved/132 checked packages.
Whole-tree Ruff/Black, strict Sphinx, real HTTP startup/root/docs smoke and
pip-audit pass; no known vulnerabilities (local editable distribution skipped).
Pre-commit first reformatted the newly added PostgreSQL test; rerun passes.
No source/test behavior changed after those results; final evidence is prose.
