# Bring the standards into a project repository

For the copyable manifest, dependency installation, CI example, and contract
validation code, start with [Use the platform in a project](using-the-platform.md).
This page is the adoption checklist to use during project planning and review.

Start with the consumer's work, not with a list of tools. Decide what the
project builds, who changes it, what data crosses its boundaries, and what
evidence reviewers need. Then choose only the platform profiles that fit.

## 1. Select relevant profiles

Create `.engineering/project.yaml` in the consumer repository. For a Python
library with documentation and no LLM agent, a starter manifest might be:

```yaml
schema_version: 1
project:
  name: my-library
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

Use `pydantic-ai` only if the project contains LLM agents. Remove Python
profiles for other languages. Select database, data, ML, deployment, and
performance profiles only where the project needs them.

The manifest currently records the project's choices; profile resolution and
automatic tool configuration are future platform capabilities. Apply the
selected checks in the project's own CI and document any temporary manual
procedure.

## 2. Explain the important flows

When a change moves data across a component or trust boundary, include a small
Mermaid data-flow diagram with the code and docs. For example, an API feature
might show the caller, request validation, service, database, and response.
Label arrows with real data such as `validated request`, `query`, or `response`.
Use the [documentation standards](../governance/documentation-standards.md)
to keep the diagram focused and accurate.

## 3. Make the checks visible

For Python projects, use locked dependencies, Ruff, Black, mypy, and pytest.
Build Sphinx docs with warnings treated as errors. Add secret and dependency
scanning. Require the aggregate CI gate and independent review for protected
branches. For each integration or release, link evidence to the exact commit
SHA.

## 4. Review the data flow with the code

Reviewers should be able to trace the changed value from its source through any
validation or transformation to its destination. Confirm the tests cover the
boundary and that the documentation describes the same behavior. When a
diagram is stale, update it before approving the feature.
