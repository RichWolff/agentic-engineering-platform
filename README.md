# Agentic Project Scaffold

Start a Python **3.14+** agent application from source. Keep the typed FastAPI
service, Pydantic AI agent, bounded workflow, external storage, tests and CI;
replace the example domain with your project. This is a template you own and
adapt, not an installed governance platform.

## Run a complete offline example

```sh
uv python install 3.14
uv sync --locked --all-groups
uv run agentctl doctor
uv run agentctl workflow run --fixture \
  --state-root /tmp/my-agent-state \
  --seed https://fixture.example/ --objective "Find refund period"
```

The last command prints a cited JSON report, including the fixture's 30-day
refund statement, run ID, source hashes and external artifact references. It
uses actual Pydantic AI orchestration with TestModel and bundled pages: **no
provider credentials, paid calls or public website request**. `/tmp` is a local
demo choice; choose durable user-owned storage for real work.

```sh
AGENT_STATE_ROOT=/tmp/my-agent-state AGENT_FIXTURE=1 \
  uv run uvicorn app.main:app --host 127.0.0.1 --port 8767
```

Keep the server running; open <http://127.0.0.1:8767/docs>. POST `/research` with
`examples/research-request.json`. `/health` checks liveness; `/ready` checks
configured state. Without AGENT_STATE_ROOT only the core API is available;
execution explicitly returns `not_configured`. This is a single-operator
service: add your deployment's authentication and authorization perimeter.

## Connect a model and run the agent

The reference workflow is a bounded research agent. Install provider support,
configure model IDs and credentials in `.env`, then run an objective against a
public seed URL. The full journey, provider notes, expected report fields and
troubleshooting are in the [live-model quick start](docs/application/quickstart.md).

```sh
cp .env.example .env
uv sync --locked --group models
```

Add available model IDs as comma-separated lists in `.env`, for example:

```sh
SCAFFOLD_OLLAMA_MODELS=qwen3,llama3.3
SCAFFOLD_OPENAI_MODELS=your-openai-model-id
SCAFFOLD_ANTHROPIC_MODELS=your-anthropic-model-id
```

Start Ollama and pull tool-capable models; add OpenAI and Anthropic API keys to
their `SCAFFOLD_OPENAI_API_KEY` and `SCAFFOLD_ANTHROPIC_API_KEY` `.env` settings.
`.env` is ignored by Git. Select a provider to see its configured choices in CLI
help, then use one model:

```sh
uv run agentctl workflow run --provider ollama --help
```

Then execute the live workflow:

```sh
uv run agentctl workflow run \
  --state-root "$HOME/.local/share/my-agent-state" \
  --seed https://example.com/ \
  --objective "Find the support contact and quote the source" \
  --provider ollama \
  --model qwen3 \
  --use-model
```

It retrieves the page, asks the selected model to extract evidence, verifies
quotes, and prints a cited JSON report. This makes live website and model
requests; fixture mode above is the offline path and does not validate provider
credentials. Choose `openai` or `anthropic` with `--provider` for hosted models;
Claude web subscriptions do not provide Anthropic API access.

For direct model chat without research, try a one-shot prompt or start an
interactive session (enter `/exit` to leave):

```sh
uv run agentctl chat --provider ollama --model qwen3 "Hi, what can you help with?"
uv run agentctl chat --provider ollama --model qwen3
```

Chat calls the selected model directly, has no tools, and keeps conversation
history only until the process exits. See [chat and model setup](docs/application/quickstart.md).

## Create your project

Use GitHub's template flow **after an administrator enables the template flag**,
or create an independent local source repository now:

```sh
uv run agentctl init ../my-agent --name my-agent --template .
cd ../my-agent
uv sync --locked --all-groups
make verify
```

Initialization refuses overwrites, resets assignment history, substitutes project
identity and omits this delivery's planning records. It creates local Git on
main; it does not create remotes, copy GitHub settings or grant approvals.
See [project creation](docs/getting-started/create-project.md) and
[upgrade guidance](docs/application/upgrades.md). Review licensing with the
maintainer before redistribution; this checkout has no LICENSE file.

## Choose your next task

| Goal | Start here |
| --- | --- |
| Understand entities and allowed flow | [Ontology](docs/architecture/ontology.md) |
| Run/extend the research example | [Application guide](docs/application/quickstart.md) |
| Add a tool, skill, workflow, agent or synthetic integration | `uv run agentctl scaffold --help`, then [extension guide](docs/application/extensions.md) |
| Select a local/hosted model or approved MCP search | [Configuration](docs/application/configuration.md) |
| Inspect, recover, deploy or roll back | [Operations](docs/application/operations.md) and [local deployment](deploy/README.md) |
| Understand trust boundaries and limitations | [Security](SECURITY.md) |
| Learn packages and CI choices | [Toolchain](docs/architecture/ci-and-toolchain.md) |

## Repository map

Read the README in an affected folder before editing. Folders are useful
boundaries, not a layout enforcement gate.

```text
.
├── app/                    # Owned application package; no import-time I/O
│   ├── agents/             # Bounded Pydantic AI agents and factory
│   ├── api/                # Typed HTTP adapters, health and readiness
│   ├── artifacts/          # External opaque output storage; UUID references
│   ├── catalog/            # Offline versioned capability documentation
│   ├── commands/           # CLI adapters to the same services as HTTP
│   ├── config/             # Validated providers, profiles, state and storage
│   ├── contracts/          # Pydantic requests, outputs and persisted records
│   ├── fixtures/           # Public synthetic website assets for offline demos
│   ├── generators/         # Working component examples; never overwrite files
│   ├── integrations/       # Actual MCP client + synthetic platform/data ports
│   ├── memory/             # Optional completed-run history; no automatic recall
│   ├── persistence/        # SQLAlchemy state and packaged Alembic migrations
│   ├── runtime/            # Registries, permissions and bounded step execution
│   ├── skills/             # Reusable native analysis/evidence procedures
│   └── workflows/          # Research and explicit scheduled-tick composition
├── config/                 # Nonsecret operator configuration examples
├── examples/               # Copyable typed request/snapshot/schedule examples
├── deploy/                 # Owned local digest deployment, backup and rollback
├── evals/                  # Handoff rubric + deterministic application evals
├── tests/                  # Unit, contract, transport, e2e and security tests
├── scripts/                # Docs publication and disposable service/project smoke
├── docs/                   # Sphinx guides, architecture, runbooks and references
├── .agents/skills/         # Canonical coding procedures; not runtime skills
├── .claude/                # Thin discovery adapters to shared roles/skills
├── .engineering/           # Role briefs, task examples and contribution settings
└── .github/                # CI, Pages, manual image publishing and review setup
```

The upstream template checkout also keeps `.planning/` requested scope and
`planning/` delivery evidence. The initializer omits those historical records.

`app/main.py` composes HTTP; `app/cli.py` composes agentctl; `app/resources.py`
composes model/history/artifact dependencies. Runtime state, completed history,
artifacts and curated memory are different. Select external paths; there is no
repo-local data or memory directory and no automatic memory recall.

## Verify and extend

```sh
make verify                   # Lint, types, deterministic tests/evals, docs, HTTP smoke
make security                 # Dependency audit and Bandit (network audit required)
make test-integration         # Explicit local MCP, Docker and PostgreSQL checks
uv run python scripts/smoke_generated_project.py --container
```

Default tests disable live model requests. Optional live inference requires your
selected provider/model and explicit use; mock results do not measure model
accuracy. GitHub jobs preserve stable quality check names and add container,
migration and generated-project evidence. GHCR publication is manual and off
until configured; there is no deployed production target or configured branch
protection implied by these files.

The staff behavioral UX/UI role owns the frontend **and** developer/ops docs
journey. Engineers own maintainability, full typing, TDD, explanatory docstrings
and operational correctness. See [AGENTS.md](AGENTS.md),
[CONTRIBUTING.md](CONTRIBUTING.md) and the focused coding skills. Development
instructions do not sandbox an assistant; runtime capability permissions apply
to the tools this application explicitly supplies.
