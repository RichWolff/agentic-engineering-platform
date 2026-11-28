# Agentic Engineering Platform

This is a Python library of validated governance contracts plus a reference
repository for teams using coding agents. It documents how to scope agent work,
check a candidate commit, and collect reviewable evidence. This repo is its own
first consumer.

## Bootstrap status

Release 0.0 establishes repository policy, a Pydantic contract package,
reproducible Python tooling, CI, security scanning, and strict Sphinx docs.
Remote branch protection, required checks, and Read the Docs publication still
require repository-administrator setup; see [bootstrap operations](docs/governance/bootstrap.md).

This package does not run or sandbox agents, enforce allowed paths, resolve the
sample manifest, or configure CI. Today those controls require repository
instructions, manual review, and project-owned workflows.

## Develop this repository

```sh
git clone https://github.com/RichWolff/agentic-engineering-platform.git
cd agentic-engineering-platform
uv sync --locked --all-groups --extra docs
uv run ruff check .
uv run black --check .
uv run mypy src
uv run pytest --cov=agentic_engineering_platform --cov-fail-under=80
SPHINX_STRICT=1 uv run sphinx-build -W -b html docs docs/_build/html
```

Start with [the contributor code map](docs/getting-started/developing-the-platform.md),
[`AGENTS.md`](AGENTS.md), and [contribution steps](CONTRIBUTING.md). The main
areas are `src/` (contracts), `.engineering/` (policy records),
`.github/workflows/` (CI), `tests/`, and `docs/`.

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

### 4. Validate evidence contracts

The package validates records produced by your workflow. It does not run the
checks or fetch the evidence URL:

```python
from agentic_engineering_platform.governance import CheckResult

result = CheckResult(
    name="tests",
    result="passed",
    evidence="https://github.com/acme/project/actions/runs/123",
)
print(result.model_dump())
```

For the full project adoption path, see the
[integration guide](docs/getting-started/using-the-platform.md). The project
manifest and exception registry describe this repository's policies and
temporary manual controls.
