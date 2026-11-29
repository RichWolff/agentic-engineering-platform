# CI and tool choices

The example CI runs standard code, test, documentation, security, and startup
checks on Python 3.14. Adapt these defaults and coverage thresholds to the project.
The aggregate `quality-gate` fails if any required job fails or is skipped.

| Tool / job | Purpose and reason |
| --- | --- |
| uv and uv.lock | Sync the same dependency versions for developers and CI; the project is an application, not a wheel distribution |
| FastAPI + Uvicorn | Typed HTTP endpoints and an ASGI server |
| Pydantic | Validate HTTP, task, and history records; pydantic-settings validates explicit configuration |
| Ruff + Black | Lint, docstring presence for modules/public interfaces, and consistent formatting |
| Strict mypy | Check application, test, evaluation, and script types |
| pytest + coverage | Verify behavior; enforce 80% application coverage; HTTPX supports FastAPI test clients |
| pre-commit | Run Python 3.14 hooks for lint, format, file hygiene, and secrets; Ruff/Black pins match pyproject.toml |
| Gitleaks + pip-audit | Detect secrets and known dependency vulnerabilities |
| Sphinx + MyST + Mermaid | Build strict task-oriented documentation and boundary diagrams |
| PyData Sphinx Theme + Sphinx Design | Responsive sidebar, search, page outlines, and task cards |
| Pydantic AI (optional models group) | Construct explicit provider adapters; no agent/model call, installed in all-groups CI for offline construction tests |
| Offline evaluations | Grade declared handoffs and regress the rubric with labeled synthetic cases; separate from code tests and approval |
| Server smoke check | Start the actual ASGI process, verify `/health`, and terminate it reliably |

CI jobs are `python-quality`, `application-tests`, `documentation`, `security`,
`offline-evaluations`, and `service-startup`; all feed the required `quality-gate`.
There are no custom scaffold, structure, or rendered-site validators. Sphinx
publishes existing folder READMEs; a missing folder guide does not fail the build.
There is no package publication job. See [security](../security.md) for reporting
and runtime exposure boundaries. Pydantic AI is the approved application agent framework. Its provider SDKs
are optional for core startup; all-groups development/CI installs them to test
construction offline. No agent runs and no model is invoked. Tool configuration can check docstring presence, but reviewers
must judge whether explanations are useful. TDD chronology and UX/ops review
also require real PR evidence rather than inferred CI results.


## Follow a candidate through CI

```{mermaid}
:zoom:

flowchart TB
accTitle: Six required CI jobs report results for one candidate commit
accDescr: A candidate commit and lockfile define the environment. Six jobs run checks and feed an aggregate gate. Independent approval remains a separate prerequisite for integration when remote protections are configured.
  subgraph source["1. Candidate"]
    direction LR
    sha[Commit SHA] -->|uv.lock| environment[Python 3.14]
  end
  subgraph checks["2. CI"]
    direction LR
    jobs[Six required jobs] -->|results| gate[Quality gate]
  end
  subgraph integration["3. Review"]
    direction LR
    reviewer[Human review] -->|approval| main[Main integration]
  end
  source -->|locked checkout| checks
  checks -->|check evidence| integration
```

The six jobs run independently; the aggregate requires every result to succeed.
Configure branch protection in the new repository to require that gate and
review. Without remote settings, these files alone cannot prevent a merge.
