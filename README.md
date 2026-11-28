# Agentic Engineering Platform

The platform provides reusable engineering governance and tooling for
AI-assisted software projects. It is its own first consumer: this repository
maintains an engineering manifest and applies the standards it distributes.

## Bootstrap status

Release 0.0 establishes repository policy, a Pydantic contract package,
reproducible Python tooling, CI, security scanning, and strict Sphinx docs.
Remote branch protection, required checks, and Read the Docs publication still
require repository-administrator setup; see [bootstrap operations](docs/governance/bootstrap.md).

## Development

Install `uv`, then run:

```sh
uv sync --locked --all-groups
uv run pre-commit run --all-files
uv run pytest
SPHINX_STRICT=1 uv run sphinx-build -W -b html docs docs/_build/html
```
