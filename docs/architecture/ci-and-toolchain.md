# Packages, CI and why they are here

Run `make verify` before handing a change to another engineer. It runs pinned
format/lint checks, strict typing, deterministic tests and evaluations, strict
Sphinx and actual HTTP startup smoke. `make security` additionally audits the
installed lockfile dependencies and runs Bandit. Network audits are separate
from the credential-free application tests.

| Package/tool | Purpose | Why this choice |
| --- | --- | --- |
| Python 3.14, uv, uv.lock | Interpreter, local application packaging and locked dependency setup | One reproducible application environment and agentctl entry point |
| FastAPI, Uvicorn | Typed HTTP/OpenAPI and ASGI serving | Small API adapters share workflow contracts with CLI |
| Pydantic, pydantic-settings | Validated boundary records and explicit environment settings | Reject unknown input; exclude credentials from serialization |
| Pydantic AI slim | Actual agent/tool execution, TestModel, usage limits | Reuse upstream typed agent primitives; optional provider SDK group |
| Typer | agentctl commands and generated help | Same services, explicit operator paths and selections |
| SQLAlchemy, Alembic, psycopg | Run/step state and migrations on SQLite/PostgreSQL | Durable checkpoints and tested fresh/N-1 upgrades |
| MCP SDK, JSON Schema | stdio/Streamable HTTP sessions and reviewed remote contracts | Standard transport, typed envelopes and schema-pinned approval |
| HTTPX, HTTPcore, defusedxml | Protocol clients, connection-pinned native public retrieval, safe sitemap parsing | Bound network I/O and reject unsafe XML/destinations |
| pytest, pytest-cov | Behavioral contracts, e2e, security, migration and deployment evidence | Tests assert observable outcomes, not folder conformance |
| mypy, Ruff, Black | Full typing, lint/docstring presence and formatting | Keep generated and handwritten source maintainable |
| pre-commit, Gitleaks | Local checks and secret scanning | Catch issues before handoff; humans still review semantics |
| pip-audit, Bandit, Trivy, actionlint | Dependency/code/image/config/workflow scans | Complement behavior tests; no single scan certifies security |
| Sphinx, MyST, PyData theme, Mermaid | Task guides and offline reference publication | Readable developer navigation and simple data-flow diagrams |
| Docker, Compose | Non-root application image and owned local deployment | Disposable verification, explicit digest and compatible rollback |

The package is the downstream application itself. No removed
`agentic_engineering_platform` package, policy installer, scaffold-layout gate,
visual workflow builder or real platform/data connector is reintroduced.

## Allowed delivery flow

```mermaid
flowchart TB
  subgraph change[Change]
    A[Scoped branch] -->|failing test| B[Implement and refactor]
  end
  subgraph evidence[Evidence]
    C[Quality and security] -->|offline fixtures| D[Docs and smoke]
  end
  subgraph decision[Decision]
    E[Independent review] -->|authorized promotion| F[Verified digest]
  end
  change -->|candidate SHA| evidence
  evidence -->|recorded results| decision
```

CI preserves `python-quality`, `application-tests`, `offline-evaluations`,
`documentation`, `security`, `service-startup` and `quality-gate`. Additional
`container-startup`, `migrations` and `generated-project` checks establish
actual disposable behavior. Actions use immutable SHAs, read-only default
permissions, concurrency limits and deadlines. Default application tests need
no model credentials; local MCP integration sessions are real protocol tests.

The optional manual image workflow requires configured administrator controls
and tests the exact candidate digest before verified promotion. Its SBOM and
provenance configuration is not a claim that publication occurred. There is no
configured live staging/production target. Template copies must configure their
own required checks, branch protection, environments and permissions; see
[repository setup](../governance/repository-setup.md).
