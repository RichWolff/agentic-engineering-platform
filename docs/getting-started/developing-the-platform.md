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
uv run python scripts/check_structure.py
uv run python scripts/smoke_service.py
SPHINX_STRICT=1 uv run sphinx-build -W -b html docs docs/_build/html
uv run python scripts/check_docs_site.py
```

Write and execute a failing behavior test before implementation. Record red
and green commands in the PR, then refactor. The UX designer reviews the user
journey and documentation; engineers review technical correctness and ops
handoff. Protected policy/CI changes need independent human approval against
the final SHA. All directory guides appear in [folder guides](../folder-guides/index).
