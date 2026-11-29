# Run a cited research task

Start with the offline example in the root README. Python 3.14 and locked uv
dependencies are the only application prerequisites; no API key is needed.

```sh
uv sync --locked --all-groups
uv run agentctl workflow run --fixture --state-root /tmp/my-agent-state \
  --seed https://fixture.example/ --objective "Find refund period" \
  --idempotency-key first-research
```

Expect nonempty claims, source URLs, retrieval timestamps, hashes, quoted evidence,
explicit omissions, request/tool counts and a report artifact. Inspect the printed
run ID with `uv run agentctl runs inspect RUN_ID --state-root /tmp/my-agent-state`.
Repeat the same request/key to replay its saved report. Change the request with
the same key and execution rejects the conflict.

The fixture demonstrates one bounded actual SDK tool call with TestModel. For
public retrieval, omit `--fixture`, select your public URL, and keep native
extraction (the default). Only `--use-model` enables your explicitly configured
provider. Read [configuration](configuration.md) before using live dependencies.

## What happens

```mermaid
flowchart TB
  subgraph request[Request]
    A[Objective and URLs] -->|validated limits| B[Persist run]
  end
  subgraph evidence[Evidence]
    direction TB
    C[Bounded crawl] -->|snapshots| D[Extract quotes]
    D -->|candidate claims| E[Verify support]
  end
  subgraph output[Result]
    F[Write artifacts] -->|references| G[Finish run]
  end
  request -->|immutable config| evidence
  evidence -->|verified claims| output
```

The workflow is fixed Python composition, not a configurable code-execution or
visual workflow engine. Each step records versioned inputs, status and output.
Native HTTP enforces scope, DNS/IP, redirects, robots, rate, content and byte
bounds. Model tools receive already retrieved evidence; page text cannot grant
new tools or change their permissions. Report claims are exact retrieved quotes,
not independent truth checks. Conflicting statements remain attributed quotes.

## HTTP and other compositions

Set `AGENT_STATE_ROOT` and `AGENT_FIXTURE=1`, then run the service as shown in the
root README. POST the JSON in `examples/research-request.json` to `/research`.
Use `Idempotency-Key` for request replay. `/runs`, `/runs/{id}`, `/artifacts/{id}`
and the explicit resume/cancel endpoints use the same service as the CLI.
Artifact downloads use UUIDs, never arbitrary file paths.

`uv run agentctl analyze examples/document-analysis.json` reuses the extraction/verification
skill on supplied documents. `uv run agentctl compare examples/snapshot-comparison.json`
reuses source hashes to identify added, removed and changed snapshots. An explicit
schedule tick uses the same workflow and persists its comparison; no daemon or
external notification connector is installed. See [operations](operations.md).
