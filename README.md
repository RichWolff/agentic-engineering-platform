# Agentic Engineering Platform

The platform provides reusable engineering governance and tooling for
AI-assisted software projects. It is its own first consumer: this repository
maintains an engineering manifest and applies the standards it distributes.

## Bootstrap status

Release 0.0 establishes repository policy, a Pydantic contract package,
reproducible Python tooling, CI, security scanning, and strict Sphinx docs.
Remote branch protection, required checks, and Read the Docs publication still
require repository-administrator setup; see [bootstrap operations](docs/governance/bootstrap.md).

## Documentation and data flows

The docs explain how agents are scoped to assigned paths, how a candidate moves
through CI and independent review, and which tools support those controls.
The current scope controls rely on instructions and manual review; this repo
does not yet sandbox agents or automatically lease file paths. See
[the public documentation site](https://richwolff.github.io/agentic-engineering-platform/),
[consumer setup guide](docs/getting-started/using-the-platform.md),
[agent boundaries](docs/architecture/agent-boundaries.md),
[CI and toolchain choices](docs/architecture/ci-and-toolchain.md),
[reusable patterns](docs/architecture/patterns.md),
[the architecture flow](docs/architecture/data-flows.md),
[documentation standards](docs/governance/documentation-standards.md), and
[publishing options](docs/hosting.md).

## Integrate into a project repository

The current bootstrap release provides a small Python package with validated
Pydantic governance contracts. It does not yet provide a profile installer or
an engineering CLI, so consumers adopt the documented controls and checks
manually.

### 1. Install the package

The repository is public, so no GitHub authentication is needed to install the
package. In a `uv`-managed Python project, add the platform pinned to an approved commit
or release tag. For this release:

```sh
uv add "agentic-engineering-platform @ git+https://github.com/RichWolff/agentic-engineering-platform.git@v0.0.1"
```

Commit the resulting `pyproject.toml` and `uv.lock` changes. Upgrade only after
reviewing a newer approved commit and its release evidence. The package
requires Python 3.11 or newer.

### 2. Add a project manifest

Create `.engineering/project.yaml` in the consuming repository and choose only
profiles that match its stack. For example:

```yaml
schema_version: 1
project:
  name: my-project
  role: consumer
  python: ">=3.11"
profiles:
  required:
    - git-core
    - python-core
    - python-library
    - security-enhanced
  conditional:
    docs: when-project-documentation-exists
policies:
  integration_contracts: pydantic
  llm_agent_framework: pydantic-ai
```

Remove Python profiles for non-Python projects, and require `pydantic-ai` only
when the repository contains LLM agents. Add database, ML, data, performance,
or deployment profiles only when relevant. Until profile resolution is
implemented, this manifest records the selected policies for maintainers and
reviewers; it does not automatically configure tools.

### 3. Adopt the repository controls

Use the platform's [engineering constitution](docs/governance/constitution.md)
and [bootstrap procedures](docs/governance/bootstrap.md) as the starting point
for the consuming repository's `AGENTS.md`, contribution guide, and pull
request checks. Keep project-specific instructions and add the relevant
requirements: isolated worktrees for parallel features, explicit ownership,
independent review against an exact commit SHA, Pydantic for persisted or
integration contracts, and documentation updates with each feature.

For Python consumers, configure Ruff, Black, mypy, pytest, secret scanning,
dependency auditing, and a CI quality gate in their own workflow. For an LLM
agent, use Pydantic AI and validate its tool inputs and outputs. For docs,
configure a strict Sphinx build. Protect the default branch and require the
quality gate and independent review in the repository's hosting settings.

### 4. Use the contracts

The bootstrap package currently exports `BootstrapException`,
`GovernanceChangeRequest`, and `ReleaseEvidence`:

```python
from agentic_engineering_platform import BootstrapException

exception = BootstrapException.model_validate(record)
```

Use these models when storing bootstrap exceptions or release evidence. Do not
mark a lifecycle transition or release gate complete without evidence. The
platform's acceptance criteria and automation are still being developed; see
the [project engineering manifest](.engineering/project.yaml) and exception
registry for the current self-governance status.

## Development

Install `uv`, then run:

```sh
uv sync --locked --all-groups --extra docs
uv run pre-commit run --all-files
uv run pytest
SPHINX_STRICT=1 uv run sphinx-build -W -b html docs docs/_build/html
```
