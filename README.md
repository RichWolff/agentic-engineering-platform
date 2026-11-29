# Agentic Project Scaffold

Start a Python **3.14+** FastAPI project with typed contracts, TDD, established
CI, and instructions for a staff behavioral UX/UI designer and full stack
engineers. Create your own repository from this template; develop its code there.
The first service is a health API. Application agents, tools, and workflows
have documented extension points and do not execute yet.

## Create, run, verify

Use GitHub's **Use this template → Create a new repository** after the template
setting is enabled. Follow [project setup](docs/getting-started/using-the-platform.md)
to rename metadata, set maintainers, and enable repository protections.

```sh
uv python install 3.14
uv sync --locked --all-groups
uv run uvicorn app.main:app --reload --port 8767
```

Keep that terminal running. Open `http://127.0.0.1:8767/`; the service redirects
to its interactive API docs. Port 8000 may already belong to nginx or another
service; this starter uses 8767. These localhost URLs work when the browser
and Uvicorn run on the same computer. In another terminal:

```sh
curl --fail http://127.0.0.1:8767/health
```

Expect HTTP 200 and `{"status":"ok"}`. No model credentials, database, or login
are needed. Read [operations](docs/operations.md) for startup without reload,
shutdown, logs, configuration, troubleshooting, and rollback.

## Browse from another computer

If Uvicorn runs on a server and Safari runs on your Mac, `127.0.0.1` in Safari
means your Mac. Choose one of these access methods:

- **SSH tunnel:** keep the default localhost server running. On your Mac, run
  `ssh -N -L 8767:127.0.0.1:8767 user@server`, replacing `user@server` with your
  actual SSH login. Keep the tunnel open, then browse `http://127.0.0.1:8767/`.
- **Private-network preview:** on the server, run
  `uv run uvicorn app.main:app --host 0.0.0.0 --port 8767`. Browse
  `http://SERVER-IP:8767/`, replacing SERVER-IP with its reachable LAN or
  Tailscale address. The starter has no login; apply your project's access policy.

A foreground server stops when its terminal/process ends. To keep a preview
running independently of an agent session, use the user-service instructions
in [operations](docs/operations.md#keep-a-preview-running).

## Repository map

Each maintained directory has a README explaining what belongs there, its
interfaces, immediate contents, relevant tests/commands, and parent guidance.
Read the local guide before changing code. Generated builds, caches, virtual
environments, and third-party files are excluded from this documentation rule.
The published docs include these same READMEs rather than another edited copy.

<!-- repository-tree -->
```text
├── .claude/ — Claude Code adapters
│   └── agents/ — Claude Code agent definitions
├── .engineering/ — Engineering records
│   └── roles/ — Development agent roles
├── .github/ — GitHub collaboration
│   └── workflows/ — Repository automation
├── app/ — Service application
│   ├── agents/ — Application agent extension point
│   ├── api/ — HTTP adapters
│   ├── contracts/ — Boundary contracts
│   ├── tools/ — Tool extension point
│   └── workflows/ — Application workflow extension point
├── docs/ — Published project guidance
│   ├── _static/ — Documentation assets
│   ├── _templates/ — Documentation templates
│   ├── architecture/ — Architecture and ontology
│   │   └── decisions/ — Architecture decision history
│   ├── getting-started/ — Developer onboarding
│   ├── governance/ — Engineering governance
│   └── reference/ — Interface reference
├── scripts/ — Engineering checks and docs support
└── tests/ — Behavior verification
    ├── agents/ — Agent test extension point
    ├── api/ — HTTP contract tests
    ├── tools/ — Tool test extension point
    └── workflows/ — Workflow test extension point
```
<!-- /repository-tree -->

Start with [application code](app/README.md), [tests](tests/README.md),
[engineering roles](.engineering/roles/README.md), [CI](.github/workflows/README.md),
[documentation](docs/README.md), or [engineering scripts](scripts/README.md).

## Shared vocabulary and agent roles

Read [the ontology](docs/architecture/ontology.md) and [AGENTS.md](AGENTS.md).
Development agents edit the repository; application agents reason at runtime;
tools provide capabilities; workflows orchestrate; contracts validate data.
GitHub Actions workflows automate repository checks, not application tasks.

The [staff behavioral UX/UI designer](.engineering/roles/ux-designer.md) owns
frontend AND documentation journeys, including root/folder READMEs. The
[full stack engineer](.engineering/roles/full-stack-engineer.md) owns typed,
maintainable code, TDD, meaningful module/function docstrings, and accurate ops
handoff. Codex uses AGENTS.md; Claude Code and Copilot have thin adapters to the
same role briefs. These instructions do not sandbox agents or launch a team.

## Make a first change

Read the local README, record scope and acceptance criteria, and work on a
feature branch. Write and run a failing test, implement, then refactor. Run:

```sh
uv run pre-commit run --all-files
uv run ruff check .
uv run black --check .
uv run mypy
uv run pytest --cov=app --cov-report=term-missing
uv run python scripts/check_structure.py
uv run python scripts/smoke_service.py
SPHINX_STRICT=1 uv run sphinx-build -W -b html docs docs/_build/html
uv run python scripts/check_docs_site.py
```

Update the affected folder guide and interface docs; request independent review
of the final SHA. See [contributing](CONTRIBUTING.md), [developer setup](docs/getting-started/developing-the-platform.md),
and [CI rationale](docs/architecture/ci-and-toolchain.md). CI cannot prove TDD
chronology or usability; attach actual red/green and UX/ops review evidence.

## Adoption and limitations

Read the [security policy](docs/security.md) before reporting vulnerabilities or
changing access controls. Keep local secrets/session output out of versioned
files; sanitized configuration examples remain versioned.

Repository settings, Pages, Read the Docs, CODEOWNERS, and deployment access
controls need administrator setup per project. See [publishing](docs/hosting.md).
The current starter has no frontend, persistence, authentication, containers,
application LLM runtime, or agent orchestration engine. Pydantic AI is the
approved choice when application agents are added.

The historical `v0.0.1` tag retains the former governance library. This branch
is an application scaffold. See [migration and rollback](docs/migration.md).
