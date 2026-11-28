# Contributing

Read [AGENTS.md](AGENTS.md), the [engineering constitution](docs/governance/constitution.md),
and [bootstrap operations](docs/governance/bootstrap.md) before contributing.

Use a short-lived `feature/<issue>-<summary>` branch. For concurrent work,
create one Git worktree per feature and assign non-overlapping paths in
`docs/governance/assignments.md`. Treat packaging, contracts, policy, CI, and
documentation configuration as shared files coordinated by the project
manager.

Add or update Pydantic contracts for persisted and integration data. Add tests
for behavior and adversarial rejection cases. Update Sphinx documentation with
public interface and policy changes. Follow the
[documentation standards](docs/governance/documentation-standards.md): use a
reader-focused story, and add a simple Mermaid data-flow diagram for changes
that move data across components, trust boundaries, persistence, workflows, or
release steps. Run:

```sh
uv sync --locked --all-groups --extra docs
uv run ruff check .
uv run black --check .
uv run mypy src
uv run pytest --cov=agentic_engineering_platform --cov-fail-under=80
SPHINX_STRICT=1 uv run sphinx-build -W -b html docs docs/_build/html
```

Use Conventional Commits. Before handoff, inspect the exact final commit SHA
and request independent review. Authors cannot approve their own changes.
Changes to mandatory governance, ownership, approvals, CI permissions, and
release controls require an independent governance review.
