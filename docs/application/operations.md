# Run, inspect and recover research

Start with the offline fixture. It executes the actual workflow and SDK evidence
tool, then writes a cited report, source snapshots and checkpoints to storage you
choose. You need Python 3.14+, uv and the locked dependencies. No credentials or
public network access are needed for fixture execution.

```bash
uv sync --locked --all-groups
AGENT_STATE_PATH="$HOME/.local/state/my-agent"
uv run agentctl workflow run --fixture \
  --state-root "$AGENT_STATE_PATH" \
  --seed https://fixture.example/ \
  --objective 'Find refund period'
```

Expect JSON containing `mode: "model-double"`, a `run_id`, source-backed claims,
source URL/time/hash metadata, omissions, measured calls and an external artifact
reference. Fixture mode demonstrates mechanics; it does not benchmark a live LLM.
Keep the printed run ID for inspection.

```{mermaid}
flowchart TD
    subgraph execution["Bounded run"]
        request["Objective + URLs"] -->|"Scope + limits"| workflow["Research steps"]
    end
    subgraph persistence["External storage"]
        checkpoints[("Run + checkpoints")] -->|"Artifact refs"| files[("Sources + report")]
    end
    execution -->|"Results + evidence"| persistence
```

The workflow owns execution; the external state records what completed. Recovery
reuses successful checkpoints and reruns unfinished steps after an operator stops
the former worker.

## Inspect the result

```bash
uv run agentctl runs list --state-root "$AGENT_STATE_PATH" --limit 5
uv run agentctl runs inspect RUN_ID --state-root "$AGENT_STATE_PATH"
uv run agentctl doctor --state-root "$AGENT_STATE_PATH"
```

Replace `RUN_ID` with the printed UUID. Inspect status, step attempts, outputs,
error categories and artifact references. `doctor` reports whether deliberately
selected state is ready; it does not verify provider authentication or model
quality. Readiness inspection does not create an absent SQLite database.

For a repeated logical request, pass `--idempotency-key example-refund-1` to
`workflow run`. The same key/request/configuration replays the stored successful
result. Reusing a key for different input/configuration is rejected. A failed
run needs explicit recovery; an idempotency key alone does not retry it.

## Start the local HTTP adapter

```bash
export AGENT_STATE_ROOT="$AGENT_STATE_PATH"
export AGENT_FIXTURE=1
uv run uvicorn app.main:app --host 127.0.0.1 --port 8767
```

Keep the process running and open `http://127.0.0.1:8767/docs` on that computer.
If your browser is on another computer, use an SSH tunnel as described in the
[root operations guide](../operations.md). `127.0.0.1` always refers to the
computer running the browser.

| Route | Expected use |
| --- | --- |
| `GET /health` | Process liveness; no provider/model calls |
| `GET /ready` | Configured operational-state/schema readiness |
| `POST /research` | Bounded request to cited JSON; optional `Idempotency-Key` header |
| `GET /runs`, `GET /runs/{run_id}` | Inspect local run/checkpoint state |
| `POST /runs/{run_id}/resume` | Explicit compatible recovery after stopping the prior worker |
| `POST /runs/{run_id}/cancel` | Cancel this process's task or a queued run |
| `GET /artifacts/{artifact_id}` | Download a local artifact by UUID |

Without `AGENT_STATE_ROOT`, liveness and API docs work, but research returns
`not_configured`/503. A configured startup/state failure makes readiness fail.
The service has no login or per-user permissions; see [security](security.md)
before exposing it to anyone else.

## Know where data lives

For the fixture/default local research composition:

```text
<your external root>/research/
├── state.sqlite3   # Operational runs, step checkpoints and artifact references
├── runs/           # Completed-run history; configurable default retention
└── artifacts/      # UUID-named normalized sources and JSON reports
```

`app/memory` and `app/artifacts` contain adapter code, not runtime data. There is
no automatic recall. History retention defaults to 30 days; pruning history does
not delete operational state, artifacts or backups. The operator owns those
separate retention, export, access and deletion policies.

A saved JSON report cannot include a reference to its own bytes before those
bytes exist. The returned/persisted run output supplies that report artifact
reference; the saved report contains the claims and source artifact references.

## Configure native retrieval or a live model

Remove `--fixture` and supply explicit public seeds for real website retrieval.
Native lexical extraction is the default and makes no model requests. Review
scope, robots policies and report omissions; bounded discovery is not a complete
website inventory. CLI exposes page/depth limits; the typed API additionally
exposes byte/time/concurrency settings.

For CLI live inference, copy `.env.example` to Git-ignored `.env`, add its
provider model lists and hosted API keys, then select both `--provider` and
`--model`. Provider-specific CLI help lists the configured IDs. `agentctl chat`
sends direct messages without a workflow, tools or saved history. The workflow
and chat commands load `.env` only for their CLI provider catalog; the HTTP
adapter does not load dotenv files. Set HTTP provider credentials through the
process environment and select a model using `AGENT_CONFIG` or explicit
application settings. A named nonsecret TOML configuration can select
`research_profile`, `profiles`, state/history/artifact settings and approved MCP
search. Never place API keys, DB credentials or authorization tokens in TOML.

`--fixture` intentionally ignores live provider/config credentials and stays on
bundled TestModel/website data. Review [security](security.md) before sending
objectives/evidence to a provider or enabling an MCP server.

PostgreSQL is optional for operational state: select
`SCAFFOLD_STATE_ENABLED=true` and an explicit external
`SCAFFOLD_STATE_DATABASE_URL` through secret configuration. External artifact and
history storage are still required. Pass the same `--config` to migration and
run-inspection commands when using configured state. The optional local deployment
helper handles SQLite only; PostgreSQL backup/recovery needs its own approved,
tested procedure.

## Migrate, cancel and recover

```bash
uv run agentctl migrate --state-root "$AGENT_STATE_PATH"
uv run agentctl runs cancel RUN_ID --state-root "$AGENT_STATE_PATH" --fixture
uv run agentctl runs resume RUN_ID --state-root "$AGENT_STATE_PATH" --fixture
```

Migration applies packaged Alembic upgrades to explicitly chosen local SQLite
state or the configured database selected with `--config`. Configured research
startup also applies forward migrations. Back up
existing state first; inspect the deployed image's expected revision before
changing running application versions. Unknown/divergent revisions need operator
investigation, not automatic downgrade.

Cancellation affects a queued run or an execution owned by the same service
process. A separate CLI process cannot kill another worker's running task. Use
that worker's API/process controls, confirm it stopped, then resume. The scaffold
has no distributed lease/fencing service. Completed checkpoints are reused;
external effects before an uncommitted checkpoint may repeat.

Recovery requires the same workflow version and compatible fixture/model/search
selection. Keep the original configuration with its deployment records. The API
resumes under its configured `AGENT_CONFIG`. Pass the original
`--config /absolute/config.toml` to CLI resume/cancel and to inspection commands
when they need its database selection. A changed configuration is an explicit
`schema_drift` failure rather than an implicit switch of provider or permissions.

## Diagnose failures

| Observation | Next action |
| --- | --- |
| Browser cannot connect | Keep the service running; verify host/port and any SSH tunnel |
| Research 503 `not_configured` | Choose an absolute external root and restart with `AGENT_STATE_ROOT` |
| Readiness fails | Inspect selected state/revision and disk access; liveness alone is insufficient |
| `invalid_request` | Validate typed input, public URL scope and configuration; private URLs are rejected |
| `step_failed` with no report | Inspect failed step and omissions; missing usable/relevant evidence is a possible cause |
| `budget_exceeded` or timeout | Inspect declared budgets/call counts; change limits deliberately rather than adding hidden retries |
| `schema_drift` | Restore the original compatible configuration/version before recovery |
| `idempotency_conflict` | Use the original input/config or a new key for a different logical request |
| Artifact missing | Restore the separately managed artifact store; a run reference alone does not contain file bytes |

Errors intentionally omit raw provider content, private paths and exception
strings. Use the safe trace ID and run/step state to correlate an incident; do not
turn on environment/configuration dumping to diagnose it.

## Rehearse a deployment and rollback

The optional [local deployment helper](../folder-guides/deploy/index.md) builds no registry
authority and chooses no production target. It deploys a locally installed
immutable image ID with an ownership lock, schema preflight, consistent SQLite
backup, forward migration and readiness checks. On failed startup it restores the
prior app only when the current schema is compatible; otherwise it stops the
owned app and reports `recovery_required`.

`stop` preserves state/backups/images. Never run blanket Docker prune on a shared
host. Data restoration is a separate approved operator procedure: retain the
original storage, rehearse a selected backup into new isolated storage with a
matching image, check integrity/schema/readiness and run a cited research smoke
before switching. Backups on the same host do not protect against host loss.
Optional GHCR publication is disabled until explicitly configured and manually
approved; no live deployment target is included.

Run deterministic regression and measured controls before handoff. See
[evaluation commands](../folder-guides/evals/index.md). A passing offline evaluation does
not replace review of a live model, deployment perimeter, backup restoration or
the exact release SHA.
