> The scaffold foundations below remain available. For the complete working
> application, start with [cited research](application/quickstart.md); its explicit
> service connects these adapters to checkpointed state and actual SDK agents.

# Give an agent its first bounded task

The scaffold includes a reusable development skill and typed task examples.
Start with those before adding an application LLM agent. The health API needs
no model, credential, database, or history directory.

## 1. Assign a task and choose a skill

Copy `.engineering/tasks/template.json` to a new JSON file in that folder.
Set a specific goal, actual owner, role, allowed paths, acceptance criteria,
expected artifacts, and check labels. Record the active assignment's baseline
SHA in `docs/governance/assignments.md`. Read the root/scoped instructions and
folder guides before work.

The provided `add-version.json` example asks for **GET /version**. The endpoint
is not implemented. Its `add-typed-api-endpoint` skill guides contracts, a real
failing test, implementation, documentation, and ops handoff. Merely selecting
or discovering a skill does not execute the task or grant permissions.

- Canonical procedure: `.agents/skills/add-typed-api-endpoint/SKILL.md`.
- Codex and Copilot: discover the repository skill; root instructions also name
  it explicitly. If discovery is unavailable in a client, ask it to read that file.
- Claude Code: `.claude/skills/add-typed-api-endpoint/SKILL.md` delegates to the
  same procedure. Role adapters remain under `.claude/agents`.

Read the linked skill and adapt the example task to your project. No scaffold
validation command is needed to start building.

A task says **what** outcome is assigned. A skill says **how** to approach a
recurring kind of work. A tool performs an operation; a workflow coordinates
operations. See [the ontology](architecture/ontology.md) for the full vocabulary.

## 2. Try the optional evaluation example

After work, collect the actual diff, candidate SHA, red/green test output, and
ops handoff. Record a structured submission matching `evals/models.py`.
Use real evidence references; keep private reports outside the checkout.

Try the offline synthetic regression suite:

```sh
uv run python -m evals
```

Expect JSON with `suite: synthetic-handoff-regression` and `passed: true`.
This means the complete fixture passed and the intentionally incomplete fixture
failed as expected. Both are labeled synthetic; neither ran an agent, created
the listed files, or executed the listed checks.

To assess one declared handoff:

```sh
uv run python -m evals \
  --task .engineering/tasks/add-version.json \
  --submission evals/cases/complete.json
```

The grader checks task identity, path scope, acceptance coverage, named artifacts,
and reported check results. Exit 0 means all mandatory declarations are present;
1 means criteria failed; 2 means input could not be read/validated. JSON goes to
stdout. The evaluator never runs shell commands, opens artifact links, or
verifies the actual diff. The example CI runs pytest and the synthetic suite;
these are templates to adapt, not validators for a project's layout.

An independent reviewer must inspect the evidence and exact SHA. Use the
[human rubric](reference/handoff-rubric.md) for correctness, maintainability, usability,
security, and ops readiness. A green evaluation cannot grant merge approval.

```{mermaid}
:zoom:

flowchart TB
accTitle: A development task produces evidence for independent review
accDescr: A scoped task selects a reusable skill. The developer supplies a handoff whose declarations are graded offline; an independent reviewer inspects actual evidence separately.
  subgraph assigned["1. Assign"]
    direction LR
    task[Typed task] -->|procedure name| skill[Shared skill]
  end
  subgraph work["2. Build"]
    direction LR
    tests[Failing test] -->|implementation| handoff[Diff and reports]
  end
  subgraph assess["3. Assess"]
    direction LR
    grader[Offline rubric] -->|declared results| reviewer[Human reviewer]
  end
  assigned -->|goal and scope| work
  work -->|handoff evidence| assess
```

The rubric assesses declarations. The reviewer checks actual evidence and
records approval separately. Instructions are not an execution sandbox.

## 3. Configure a provider only when needed

Provider setup supplies explicit dependencies to the reference research agent.
It constructs a Pydantic AI model; it creates no `Agent` and sends no model request.
Core startup works without installing model SDKs.

```sh
uv sync --locked --group models
```

`app.config.provider_catalog.ProviderCatalog` reads the local `.env` file for
comma-separated model catalogs and provider credentials. Start by copying
`.env.example` to `.env`; the latter is excluded from Git. `workflow run` and
`agentctl chat` load it for provider/model selection and display the selected
provider's available IDs in `--help`/`-h`:

| Setting | Required when | Purpose |
| --- | --- | --- |
| `SCAFFOLD_OPENAI_MODELS` | OpenAI selection | Comma-separated allowed model IDs |
| `SCAFFOLD_OPENAI_API_KEY` | OpenAI selection | Provider credential; never shown in CLI help |
| `SCAFFOLD_ANTHROPIC_MODELS` | Anthropic selection | Comma-separated allowed model IDs |
| `SCAFFOLD_ANTHROPIC_API_KEY` | Anthropic selection | Provider credential; never shown in CLI help |
| `SCAFFOLD_OLLAMA_MODELS` | Ollama selection | Comma-separated local model IDs |
| `SCAFFOLD_OLLAMA_BASE_URL` | Ollama selection | Local OpenAI-compatible URL; defaults to loopback |

When choosing from the local catalog, pass `--provider` and `--model` together;
the CLI rejects a model not listed for that provider. TOML profiles and direct
`SCAFFOLD_MODEL_*` settings remain available to other compositions. `.env`
catalog values do not configure the HTTP adapter; use its explicit
`AGENT_CONFIG`/environment composition.

Your future composition code calls `build_model(ModelSettings())`, injects the
result into an application agent, and owns provider client shutdown. For a
keyless compatible endpoint, the adapter uses a non-secret placeholder rather
than inheriting `OPENAI_API_KEY` from the host. Review and trust any custom base
URL before supplying a real key: the SDK sends the key to that endpoint.

All three construction paths are tested offline with outbound HTTP disabled.
No model identifier, endpoint availability, quality, cost, or live authentication
is verified. Add a typed, tested adapter and dependency when adding a provider;
do not put provider details in task or history contracts.

## 4. Choose where external history lives

Memory storage is a user decision. **Do not add a repo-local data/ or memory/
directory for runtime records.** `app/memory` contains adapter code only. The
starter does not record requests or model activity automatically.

Leave history off unless you need it. To opt in, choose a user-owned absolute
directory outside all Git checkouts and a project slug:

```sh
export SCAFFOLD_HISTORY_ENABLED=true
export SCAFFOLD_HISTORY_ROOT="$HOME/.local/share/agentic-run-history"
export SCAFFOLD_HISTORY_PROJECT=my-project
export SCAFFOLD_HISTORY_RETENTION_DAYS=30
```

`HistorySettings` reads these names. A future runner opts in explicitly:

```python
from pathlib import Path

from app.config.history import HistorySettings
from app.memory.store import HistoryStore

history = HistoryStore(HistorySettings(), repository_root=Path.cwd())
with history.record("example-task", {"goal": "sanitized example"}) as run:
    run.output = {"result": "example completed"}
```

When enabled, this writes one typed record to
`<root>/my-project/runs/<generated-uuid>.json`. A failed block records status and
exception type, then re-raises the error. If history also fails, the original
error remains primary with a generic note. A storage failure after a successful
block propagates. Disabled history creates no directories. The HTTP starter
never calls this adapter; tests simulate runner blocks without executing agents.

```{mermaid}
:zoom:

flowchart TB
accTitle: Completed runs reach external storage only through explicit configuration
accDescr: A future runner supplies JSON outcomes. User configuration selects an external root and project. The adapter writes redacted records atomically and prunes expired records only in that namespace.
  subgraph runner["1. Future caller"]
    direction LR
    block[Task block] -->|JSON outcome| adapter[History adapter]
  end
  subgraph choice["2. User choice"]
    direction LR
    settings[Explicit settings] -->|root and project| validate[Validate location]
  end
  subgraph external["3. External storage"]
    direction LR
    record[UUID JSON] -->|age cutoff| retention[Retention cleanup]
  end
  runner -->|completed run| choice
  choice -->|enabled: redacted JSON| external
```

Disabled history stops before storage. The health route does not enter this flow.

Records contain task ID, sanitized JSON input/output, aware timestamps, status,
and optional exception type. Writes are atomic. Known secret fields are
redacted recursively; arbitrary text can still contain sensitive data, so the
caller must minimize and sanitize payloads. Configuration, environment dumps,
raw exceptions, and production transcripts do not belong in history.

Records older than the configured retention period (30 days by default) are
pruned on writes. Preview a cleanup, then explicitly apply it:

```sh
uv run python -m app.memory purge
uv run python -m app.memory purge --apply
```

Only the selected project's expired, valid UUID records are deleted. Keep
filesystem permissions and backups under your control; pruning does not erase
backups. Existing symlink escapes and checkout paths are rejected, but this
adapter is not a sandbox against hostile concurrent filesystem changes. There
is no automatic recall, prompt injection, vector store, or curated knowledge
system. Add those only after defining their data and security boundaries.

## 5. Connect workflow dependencies and save an artifact

`AppSettings` gathers the three independent configuration sections.
`create_resources` is the composition point: it selects an optional model,
external history, and an artifact store, ready to pass to a workflow. The
health API stays independent. This is a wiring example rather than a runner,
plugin registry, or orchestration engine.

An artifact is generated content such as a report or file. A run record is
metadata about an attempt. Save the content once and put its reference in the
run result. To enable the local artifact adapter, choose your external location:

```sh
export SCAFFOLD_ARTIFACTS_ENABLED=true
export SCAFFOLD_ARTIFACTS_ROOT="$HOME/.local/share/my-project"
export SCAFFOLD_ARTIFACTS_PROJECT=my-project
```

History can use the same root/project or a separate user-selected location.
Both stores default off. The configuration names are listed in `.env.example`;
no configuration file is loaded implicitly.

```python
from pathlib import Path

from app.config.runtime import AppSettings
from app.resources import create_resources

resources = create_resources(AppSettings(), repository_root=Path.cwd())
with resources.history.record("example-task", {"goal": "write a report"}) as run:
    artifact = resources.artifacts.write_text("Sanitized example report")
    run.output = {"artifact": artifact.model_dump(mode="json") if artifact else None}
```

With artifact storage enabled, the file lives at
`<artifact-root>/<project>/artifacts/<generated-uuid>`. ArtifactRef contains its
ID, URI, media type, and byte count. Use `resources.artifacts.read(artifact.id)`
to read it within that project. If disabled, a write returns None and creates
nothing. History records the reference only when history is also enabled.
Construction makes no model request and starts no agent.

The adapter writes atomically and keeps runtime files outside the checkout.
It does not inspect or redact file contents: callers sanitize generated content.
Users choose access controls, backup, and artifact deletion. History retention
does not delete artifacts, which may be referenced by more than one run.
Replace the local adapter with an object-storage client when the project needs it.

```{mermaid}
:zoom:

flowchart TB
accTitle: A workflow saves content externally and records its reference
accDescr: Explicit settings compose the reference workflow's dependencies. Generated content is saved in an external artifact store, while the completed run records its typed artifact reference in external history.
  subgraph setup["1. Configure"]
    direction LR
    settings[AppSettings] -->|selected adapters| resources[Resources]
  end
  subgraph output["2. Save output"]
    direction LR
    workflow[Future workflow] -->|content bytes| artifact[Artifact store]
  end
  subgraph history["3. Record result"]
    direction LR
    reference[ArtifactRef] -->|run output| record[Run history]
  end
  setup -->|explicit dependencies| output
  output -->|file reference| history
```

The graph illustrates the opt-in example above. Use these boundaries as a
starting point and adapt them to your application's workflow and storage needs.
