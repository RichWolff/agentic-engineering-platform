# Repository engineering instructions

This repository is a Python 3.14+ FastAPI scaffold. Before work, read SECURITY.md,
the root README, `docs/architecture/ontology.md`,
`docs/governance/engineering-policy.md`, and `.engineering/project.yaml`. Read the README and any scoped
AGENTS.md in each affected directory.

## Scaffold intent

Help users start quickly with useful code, CI, tests, docs, folder examples,
and explicit configuration. These are a starting point to adapt to the project.
Do not add validators for scaffold layout, README coverage, task/skill metadata,
or site design as shipping prerequisites. Folder guides publish available
READMEs and tolerate folders without one. This checkout's contribution/review
process is separate from what a new project chooses to adopt.

## Roles and boundaries

Canonical role briefs live in `.engineering/roles/`:

- The staff behavioral UX/UI designer owns frontend AND documentation journeys,
  including root/folder READMEs, accessibility, and task completion.
- Full stack engineers own maintainable, fully typed code, TDD, contracts,
  explanatory module/function docstrings, and technically accurate ops guidance.

Development agents edit the repository. Application agents live under app/agents;
tools are capabilities; workflows orchestrate. Roles, assignments, skills,
context, artifacts, evaluations, and handoffs use the same ontology.
Canonical skills live in .agents/skills; use add-typed-api-endpoint for assigned
HTTP changes. TaskSpec JSON examples live in .engineering/tasks. A folder
README describes local purpose; AGENTS.md supplies instructions; a role brief
defines responsibility. Keep these sources consistent.
Instructions are not an execution sandbox or automatic agent scheduler.

## Change lifecycle

1. Read architecture/governance records and local guides before editing.
2. Record owner, baseline SHA, allowed paths, and acceptance criteria in
   docs/governance/assignments.md. Work on a feature branch; use isolated
   worktrees for parallel work and coordinate shared configuration changes.
3. For behavior changes, write and run a failing test, implement, then refactor.
   Record real red/green commands and outcomes in the PR. New configuration, CI, migrations, generators and documentation-generator
   behavior also require an actual failing test before implementation. Plain
   prose changes use relevant checks; never invent retrospective RED evidence.
4. Update each affected folder README and relevant published documentation.
5. Use Python 3.14 and `uv sync --locked --all-groups`. Run
   `uv run pre-commit run --all-files`, `uv run ruff check .`,
   `uv run black --check .`, `uv run mypy`, `uv run pytest --cov=app`,
   `uv run python scripts/smoke_service.py`,
   `uv run pip-audit --local --skip-editable`, and
   `SPHINX_STRICT=1 uv run sphinx-build -W -b html docs docs/_build/html`.
6. Request independent review of the exact final SHA. Record approval in the
   PR. Authors cannot approve themselves or candidate governance validators.

## Engineering and documentation

- Require Python 3.14+, uv, locked dependencies, strict typing, and Pydantic
  boundary contracts. Use Pydantic AI when adding application LLM agents.
- Add useful module and public interface docstrings; explain failures and side
  effects. Keep clients injected and imports free of network effects.
- Never commit secrets, credentials, or private data.
- Every maintained directory has a README explaining purpose, contents,
  dependencies, usage/tests, and links to its parent guide. Generated/vendor
  directories are excluded; keep the root tree synchronized.
- Tell a task-first story, grounded in implemented behavior. Add Mermaid data
  flows for meaningful boundaries, use subgraphs for separable phases, and
  label arrows with the exchanged data/event. Keep labels short; do not
  increase global label font sizes. Follow documentation-standards.md.
- After UI/diagram changes, inspect rendered HTML at desktop and narrow sizes.
  Check clipping, overlaps, and horizontal diagram scrolling. A successful
  Sphinx build is not visual evidence; report missing browser checks honestly.
- Document migration and rollback. Changes to mandatory policy, .engineering/,
  CI, security, ownership, and approval controls require independent human
  review. Remote protections must be configured per repository.


## Application runtime and operations

Use app/config for provider/history/artifact settings and app/resources.py to
compose explicit dependencies for the reference research workflow. Use app/contracts for TaskSpec, ArtifactRef,
and RunRecord, and evals for separate handoff assessment and actual deterministic runtime evaluations. Install SDKs
with the optional models group; never make paid/network model calls in default
checks. The provider factory creates no request; app/agents composes actual SDK agents with explicit tools and usage budgets. History defaults off and stores
only sanitized completed-run JSON under a user-chosen external root/project.
Artifact storage is also opt-in; save generated files externally and keep
ArtifactRef in run results. Users own artifact access, backups, and deletion.
No repo-local memory/data directory, config/environment dumps, exception messages,
or automatic recall. Instructions, skill selection, and eval passes are not
permission grants or independent approval. GET /version remains an example task.


Use `make verify` as the common local check, plus `make security` and explicitly
selected container/PostgreSQL checks when applicable. `agentctl scaffold` creates
working typed components; add behavior tests and update the explicit offline
catalog. New coding procedures live in `.agents/skills/` for component creation,
MCP, state migrations, evaluations, documentation and local operations.
`agentctl docs generate` is offline. Do not add structural conformance gates.
Research runs persist versioned configuration and checkpoints; recover only after
stopping the prior worker. MCP discovery never approves a call; fixed admin
profiles and reviewed schema hashes constrain execution. Fetched content is
untrusted evidence. No silent mutation retry, arbitrary code/argv or paid live
calls in default checks. Local deployment preserves owned state and only rolls
back compatible image/schema pairs. Remote publication/settings require explicit
authorization and independently reviewed evidence.
