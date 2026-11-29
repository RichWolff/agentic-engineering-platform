# Research workflows

Use `research.py` to turn a bounded ResearchRequest into a cited report through
plan, crawl, extract, verify, and report steps. The workflow owns deadlines,
checkpoints and final artifact references; tools own retrieval, and the
Pydantic AI agent sees only its supplied evidence tool. API and CLI use the same
ResearchService. Public website access is explicit; fixture mode stays offline.

Use `schedules.py` for one manually invoked interval tick. There is no daemon,
background timer, external notification connector, or generic scheduler. Supply
an enabled ScheduleSpec, a ResearchService, and optionally an aware UTC clock:

```python
from app.contracts.schedules import ScheduleSpec
from app.workflows.schedules import tick

spec = ScheduleSpec(id="docs.watch", enabled=True, request=request)
result = await tick(spec, service)
print(result.changes.changed)
```

Schedules default disabled; intervals range from 60 seconds to seven days.
UTC epoch-aligned interval buckets identify ticks. Exact completed buckets replay
the persisted ScheduleResult without rerunning research or writing new artifacts.
The result includes the original ResearchReport and added, removed and changed
source IDs compared by content hash with the last successful tick of that
schedule ID/version. The first success lists every source as added. These are
retrieved snapshot changes, not a complete website inventory or semantic diff.

The exact spec and nonsecret research/provider/search selection are persisted.
Changing a saved configuration requires bumping ScheduleSpec.version; the new
version starts a fresh comparison baseline. Incomplete/failed/cancelled ticks
are rejected on replay: investigate their linked state before a deliberate new
bucket. A stopped tick has no automatic recovery. ResearchService.resume is a
separate explicit operational action for research runs. Backdated new buckets
cannot compare against future successful ticks; old completed buckets can replay.

External database/artifact access, retention and backups belong to the caller.
Single-operator coordination and atomic same-bucket claiming do not provide
multi-worker scheduling or distributed exactly-once file/database writes. A
crash between artifact writes and final persistence may require investigation.
Do not delete rows to force retries without understanding those effects.

Run `uv run pytest tests/research tests/schedules tests/api/test_research.py`.
Rollback stops invoking ticks; existing schedule rows and artifacts remain
readable with their original contract version. No schema migration is added.

[Parent guide](../README.md) · [Contracts](../contracts/README.md) ·
[Persistence](../persistence/README.md) · [Ontology](../../docs/architecture/ontology.md)
