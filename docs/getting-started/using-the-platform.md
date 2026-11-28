# Use the platform in a project

The platform gives a project a shared way to state its engineering rules,
validate contracts, explain data flows, and attach evidence to changes. Start
with one project profile and a few checks. Add more profiles only when the
project needs them.

## Quick start for a Python project

Add the released package to a `uv` project and keep the dependency pinned in
`uv.lock`:

```sh
uv add "agentic-engineering-platform @ git+https://github.com/RichWolff/agentic-engineering-platform.git@v0.0.1"
```

This installs the governance models and their Python dependencies. It does
not install an agent, apply repository rules, or add CI jobs. Try a small
validated record:

```python
from agentic_engineering_platform.governance import CheckResult

result = CheckResult(
    name="tests",
    result="passed",
    evidence="https://github.com/acme/catalog-api/actions/runs/123",
)
print(result.model_dump())
```

The model accepts only `passed`, `failed`, `not_run`, or `not_applicable` and
requires evidence. It validates a result supplied by your CI; it does not run
the tests or fetch the workflow URL.

### Record the practices you intend to use

This manifest is a policy record for maintainers and reviewers. The package
does not parse it, resolve profile names, or enforce the selected practices.
Wire the relevant tools into your repo's CI yourself. This example is for a
Python library with docs and no LLM agent:

```yaml
schema_version: 1
project:
  name: catalog-api
  role: consumer
  python: ">=3.11"
profiles:
  required:
    - git-core
    - python-core
    - python-library
    - docs
    - security-enhanced
policies:
  integration_contracts: pydantic
  docs_build: sphinx-strict-with-mermaid
  documentation_storytelling: task-first
  data_flow_diagrams: required-at-component-and-data-boundaries
```

The manifest records the project's policy choices. Remove profiles that do
not match your stack; do not add `pydantic-ai` unless your project actually
has an LLM agent.

## Add checks to CI

Run the same checks locally and in CI. These commands assume your project has
already declared the corresponding development tools in `pyproject.toml` and
lockfile. The platform package does not install Ruff, pytest, Sphinx, or the
security tools for your project.

```sh
uv sync --locked --all-groups
uv run ruff check .
uv run black --check .
uv run mypy src
uv run pytest --cov --cov-fail-under=80
uv run pip-audit --local --skip-editable
SPHINX_STRICT=1 uv run sphinx-build -W -b html docs docs/_build/html
```

Make the aggregate required status check depend on each applicable job. Require
an independent reviewer for protected changes. In release notes, record which
checks ran and link them to the exact commit SHA. A successful test job does
not imply that unimplemented checks ran.

## Use Pydantic contracts at boundaries

The package currently exports three governance contracts:

- `BootstrapException` records a temporary manual control and how it expires.
- `GovernanceChangeRequest` records the policy, impact, migration, tests, and
  approving authority for a proposed policy change.
- `ReleaseEvidence` validates the evidence record attached to a release.

For example, validate an exception record before persisting it:

```python
from agentic_engineering_platform import BootstrapException

exception = BootstrapException.model_validate(
    {
        "id": "BOOT-101",
        "missing_capability": "Automated ownership leases",
        "requirement": "One owner per feature and explicit allowed paths",
        "manual_procedure": "Record owner and paths in the project assignment log",
        "responsible_owner": "Engineering project manager",
        "risks": "Manual records may be incomplete",
        "compensating_controls": "Reviewer checks changed paths against the assignment",
        "required_release": "0.2",
        "expiration_condition": "Ownership lease commands are available and adopted",
        "approval_authority": "Independent governance reviewer",
    }
)
```

The models reject unknown fields and incomplete records. Use the same pattern
for integration contracts: validate incoming data at the boundary, then pass a
typed object into application code.

## Document the data path

For a feature that moves data between services, trust zones, stores, or release
steps, write a small Mermaid data-flow diagram next to the explanation. Name
the real input, transformation, and destination on each arrow. Keep the diagram
large enough to read and split unrelated flows into separate diagrams. See the
[documentation standards](../governance/documentation-standards.md) and
[platform data flows](../architecture/data-flows.md).

## What this release does not automate yet

The package does not currently provide a profile resolver, engineering CLI,
ownership leases, feature lifecycle engine, or consumer upgrade validator.
Teams apply those patterns manually and should list any temporary exception in
their own version-controlled registry. The platform's
[bootstrap exceptions](../governance/bootstrap.md) show the format and current
limits.
