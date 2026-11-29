# Develop the scaffold or a derived project

Work on a feature branch and record its owner, scope, baseline, and acceptance
criteria. Read the local README and AGENTS.md before editing; the [ontology](../architecture/ontology.md)
explains which component owns each behavior.

```sh
uv python install 3.14
uv sync --locked --all-groups
uv run pre-commit install
uv run pre-commit install --hook-type commit-msg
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

The optional pre-commit hooks use Python 3.14 for lint, formatting, file hygiene,
and secrets. No hooks validate scaffold structure or require folder guides.
Ruff/Black versions match the project pins.

Write and execute a failing behavior test before implementation. Record red
and green commands in the PR, then refactor. The UX designer reviews the user
journey and documentation; engineers review technical correctness and ops
handoff. Protected policy/CI changes need independent human approval against
the final SHA. All directory guides appear in [folder guides](../folder-guides/index).


`make verify` groups local lint, types, deterministic tests/evals, strict docs and
HTTP smoke. `make security` adds audit/scanning. Select Docker/PostgreSQL suites
explicitly when changing their boundaries. Component work can start with
`uv run agentctl scaffold --help`; follow the [extension guide](../application/extensions.md).
