# R5.4 manual schedule ticks and independent research QA

Owner: architecture_audit, branch feature/scheduled-research, isolated worktree
/tmp/agent-scheduled-research. Baseline 8713095; parent495459b integrated for its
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
  After parent495459b integration, schedule+persistence tests33 passed.
- `uv run pytest tests/schedules tests/persistence/test_run_repository.py
  tests/research tests/api/test_research.py -q --cov=app.workflows.schedules
  --cov=app.contracts.schedules --cov-report=term-missing --cov-fail-under=90`:
  54 passed in3.57sec; new schedule contract/workflow combined coverage94.51%.
  This exercises actual offline SDK fixtures, SQLite checkpoints and source/report
  artifacts, plus schedule cancellation, safe failures and config drift.
- Strict mypy: no issues in112 source files. Initial test dict unpacking types
  were corrected; no suppressions added. Formatting passes with local worker
  support. Full final checks recorded below when complete.

## Implemented limits and persistence

ScheduleSpec defaults disabled, interval60..604800seconds, bounded
ResearchRequest, explicit ID/version. A caller invokes async tick(spec,service,
clock=aware_clock). No daemon or external notifications. Exact successful bucket
replay returns the original typed persisted result and original artifact refs;
active/failed/cancelled duplicates reject and cannot steal or retry writes.

Exact ScheduleSpec and nonsecret research selection/budgets are snapshots;
changed config on the same schedule version rejects SCHEMA_DRIFT. Bumping the
spec version deliberately resets the hash-comparison baseline. SQL filtered
latest queries avoid an arbitrary1000-row retention boundary. Source hashes
identify added/removed/changed stable source IDs from the most recent successful
same-ID/version tick; failures and other schedules are excluded.

Single-operator filesystem/DB coordination is explicit. There is no claim of
multi-worker ordering, automatic stopped-run recovery, or distributed
exactly-once effects. Existing schema revisions/legacy completed history and
artifact contents are preserved. Rollback stops invoking ticks and retains
existing records; no destructive downgrade or deletion is performed.

## Independent root research review

Source review plus the54-test offline research/API/schedule regression above
found a concrete cleanup regression: optional search ran before _retrieve's
try/finally, so a search error/cancellation leaked the already-created managed
fetcher. Standalone real RED test /tmp/test_r5_research_resource_qa.py fails
`assert fetcher.closed`; log /tmp/r5-research-resource-red.log. Reported to root
for its owned research.py correction; this branch has not changed that file.
Review is technical evidence, not independent human approval.

No UI, Mermaid, or browser behavior changed in this slice; browser visual review
was not performed. No external provider, public website, deployment or
notification was invoked. Parent owns shared CLI/README/docs integration.
