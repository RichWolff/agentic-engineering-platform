# CI and tool choices

Run the same locked checks locally and in GitHub Actions on Python 3.14.
The aggregate `quality-gate` fails if any required job fails or is skipped.

| Tool / job | Purpose and reason |
| --- | --- |
| uv and uv.lock | Sync the same dependency versions for developers and CI; the project is an application, not a wheel distribution |
| FastAPI + Uvicorn | Typed HTTP endpoints and an ASGI server |
| Pydantic | Validate boundary data; the health response is the first contract |
| Ruff + Black | Lint, docstring presence for modules/public interfaces, and consistent formatting |
| Strict mypy | Check application, test, and script types |
| pytest + coverage | Verify behavior; enforce 80% application coverage; HTTPX supports FastAPI test clients |
| pre-commit | Run Python 3.14 hooks for lint, format, file hygiene, secrets, and folder-guide/tree checks; Ruff/Black pins match pyproject.toml |
| Gitleaks + pip-audit | Detect secrets and known dependency vulnerabilities |
| Sphinx + MyST + Mermaid | Build strict task-oriented documentation and boundary diagrams |
| PyData Sphinx Theme + Sphinx Design | Responsive sidebar, search, page outlines, and task cards |
| Folder/documentation checks | Require a README per maintained directory, an accurate root tree, published guides, and compact navigation |
| Server smoke check | Start the actual ASGI process, verify `/health`, and terminate it reliably |

CI jobs are `python-quality`, `application-tests`, `documentation`, `security`,
and `service-startup`; all feed the required `quality-gate`.
There is no package publication job. See [security](../security.md) for reporting
and runtime exposure boundaries. Pydantic AI is the approved future
application agent framework; it is not installed until an application agent
is implemented. Tool configuration can check docstring presence, but reviewers
must judge whether explanations are useful. TDD chronology and UX/ops review
also require real PR evidence rather than inferred CI results.
