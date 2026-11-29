# Claude Code instructions for the FastAPI scaffold

This is a Python 3.14+ application template. Read root `AGENTS.md`, the root
README, and the README and scoped AGENTS.md for every affected folder before
editing. Follow the shared rules rather than maintaining a second policy here.

- Canonical roles live in `.engineering/roles/`: the staff behavioral UX/UI
  designer owns frontend, README, and docs journeys; full stack engineers own
  maintainable typed code, tests, explanatory docstrings, and ops correctness.
- `.claude/agents/` contains discovery adapters to those role briefs. They do
  not grant extra permissions or replace human approval.
- Use `docs/architecture/ontology.md` for development agents, application
  agents, tools, workflows, skills, context, artifacts, and handoffs. Application
  runtime extensions belong under `app/`; coding-assistant definitions do not.
- Use uv and the committed lockfile. Install Python 3.14, sync all groups, then
  follow the root README's commands. The development server uses port 8767;
  opening / redirects to interactive API docs.
- Work within the assignment on a feature branch. For behavior changes, write
  a failing test, implement, then refactor. For documentation/configuration-only
  work, record relevant checks. Update local guides and report actual evidence.
- Follow SECURITY.md. Keep credentials and private sessions out of versioned
  files. Shared configuration is committed; local settings are ignored.
- Obtain independent review against the final SHA. Do not self-approve policy,
  CI, security, or ownership changes or claim unavailable browser/test evidence.


Shared skills live in `.agents/skills`; `.claude/skills` contains thin discovery
adapters. Use the typed endpoint skill for an assigned HTTP change. Tasks live
in `.engineering/tasks`; the add-version example is not implemented. Follow the
foundation guide for offline evals, optional model construction, and user-defined
external history. The explicit research workflow runs a bounded SDK agent; imports and health checks
make no provider calls. No automatic memory recall occurs.

Use app/config/runtime.py and app/resources.py to connect optional model,
external history, and artifact storage for the explicit reference workflow. These adapters are
starting points to adapt. There are no scaffold layout, task/skill metadata, or
rendered-site validation scripts to run before shipping. Store content externally
and keep typed ArtifactRef references in run results when storage is enabled.

Use `make verify` and the focused shared skills for component generation, MCP,
migrations, evaluation, docs and local operations. Run default checks offline;
only explicit live execution may use operator-configured models/tools.
