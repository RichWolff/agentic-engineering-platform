# Develop this repository

This page is for contributors changing the platform itself. If you want to add
the package to another project, start with
[Use the platform in a project](using-the-platform.md).

## Get a working checkout

```sh
git clone https://github.com/RichWolff/agentic-engineering-platform.git
cd agentic-engineering-platform
uv sync --locked --all-groups --extra docs
```

Run the fast local checks:

```sh
uv run ruff check .
uv run black --check .
uv run pre-commit run --all-files
uv run mypy src
uv run pytest --cov=agentic_engineering_platform --cov-fail-under=80
SPHINX_STRICT=1 uv run sphinx-build -W -b html docs docs/_build/html
```

GitHub Actions runs those checks plus secret scanning, dependency auditing,
package build/import validation, and the rendered-docs structure check. See
[CI and toolchain](../architecture/ci-and-toolchain.md) for the job breakdown.

## Find the code you need

| If you are changing… | Start in… | Then update… |
| --- | --- | --- |
| A governance record or validation rule | `src/agentic_engineering_platform/governance.py` | `tests/test_governance_contracts.py` and the [API reference](../reference/api) |
| Project rules or a temporary exception | `.engineering/project.yaml` or `.engineering/bootstrap_exceptions.yaml` | Governance docs and the exception contract tests |
| CI, security, package, or docs build behavior | `.github/workflows/` and `pyproject.toml` | The [pipeline guide](../architecture/ci-and-toolchain.md) and relevant tests |
| An agent boundary or allowed change rule | `AGENTS.md` and `docs/governance/` | The [agent boundary guide](../architecture/agent-boundaries.md) and exception registry |
| A public integration path | `docs/getting-started/using-the-platform.md` | README and the [consumer checklist](consumer-repositories.md) |

## Change and hand off safely

Read the repository's
[`AGENTS.md` instructions](https://github.com/RichWolff/agentic-engineering-platform/blob/main/AGENTS.md),
[engineering constitution](../governance/constitution.md), and
[contributing guide](https://github.com/RichWolff/agentic-engineering-platform/blob/main/CONTRIBUTING.md)
before changing policy, contracts, packaging, or CI. Work on a short-lived feature branch. Record the owner,
baseline SHA, allowed paths, and acceptance criteria in the manual assignment
registry. Do not approve your own change; request independent review against
the final commit SHA.

The local assignment record and CI instructions do not sandbox an agent or
block out-of-scope filesystem writes. The reviewer must compare the final diff
with the assignment until path leases and remote protections are implemented.
