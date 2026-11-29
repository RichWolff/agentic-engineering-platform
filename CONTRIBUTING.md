# Contributing to the FastAPI scaffold

This repository supplies a starting point. Customize the application structure,
CI settings, and contributor workflow for your team; there are no scaffold,
structure, or rendered-site conformance checks to pass.

## Find the right responsibility

Read [the root README](README.md), [AGENTS.md](AGENTS.md),
[the ontology](docs/architecture/ontology.md), and the README/scoped instructions
in every affected folder. This is a Python 3.14+ application template; new
projects copy the source and own their code, configuration, and operations.

The staff behavioral UX/UI designer owns the frontend AND documentation journey,
including root/folder READMEs, accessibility, navigation, and task completion.
Full stack engineers own implementation, strict typing, contracts, TDD,
explanatory module/function docstrings, and technically accurate ops guidance.
Shared role briefs live in `.engineering/roles/`; coding-agent adapters point
to those briefs. The health API uses no model. Provider construction is optional; explicit fixture research uses an actual SDK
TestModel and a registered tool without contacting a provider.

## Set up and run

```sh
uv python install 3.14
uv sync --locked --all-groups
uv run pre-commit install
uv run pre-commit install --hook-type commit-msg
uv run uvicorn app.main:app --reload --port 8767
```

Keep the server running and open http://127.0.0.1:8767/. It redirects to /docs.
See [operations](docs/operations.md) for health checks, logs, and troubleshooting.

## Change and hand off

1. Record owner, baseline SHA, allowed paths, and acceptance criteria in the
   assignment registry. Use a feature branch and isolated worktrees for
   parallel work. Coordinate shared configuration changes with the owner.
2. Write and run a failing behavior test, implement, then refactor. Record real
   red/green commands and outcomes in the PR. Include new configuration, generator and CI behavior in TDD. For prose-only changes,
   record the relevant documentation/configuration checks instead.
3. Keep application boundaries aligned with the ontology. Validate shared data
   with Pydantic, inject external clients, and keep imports free of network effects.
4. Update affected folder READMEs and published guidance. Give ops tested
   startup/shutdown, configuration, health semantics, troubleshooting, and
   rollback instructions. Have the UX designer review user-facing journeys.
5. Run the checks below and request independent review of the final SHA.
   Mandatory policy, CI, security, and ownership changes need independent human
   review; a candidate workflow does not approve its own authority.

```sh
uv run pre-commit run --all-files
uv run ruff check .
uv run black --check .
uv run mypy
uv run pytest --cov=app --cov-report=term-missing
uv run python -m evals
uv run python scripts/smoke_service.py
uv run pip-audit --local --skip-editable
SPHINX_STRICT=1 uv run sphinx-build -W -b html docs docs/_build/html
```

Use scoped Conventional Commits, for example `feat(api): add health probe`.
Inspect changed UI/diagrams in a browser at desktop and narrow widths; Sphinx
success alone is not a visual review. Never invent review or test evidence.
Follow [SECURITY.md](SECURITY.md) for private reporting and sensitive changes.


Use `.engineering/tasks/template.json` for bounded assignments and the canonical
`.agents/skills/add-typed-api-endpoint/SKILL.md` procedure for HTTP changes.
Examples are synthetic; GET /version is not implemented. See the foundation
guide for the offline evaluator, explicit provider setup, and user-owned external
history. Default tests/evaluations need no model credentials or paid calls.

`make verify` is the common local command. Use `make security` for dependency
and code scans; select disposable container/PostgreSQL integration checks for
affected boundaries. Read the [application extension guide](docs/application/extensions.md).
