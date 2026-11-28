# Repository engineering instructions

This repository is consumer zero for the Agentic Engineering Platform. Follow
the policies in `docs/governance/constitution.md` and the project manifest in
`.engineering/project.yaml` for every change.

## Change lifecycle

1. Read the applicable architecture and governance records before changing
   shared policy, packaging, CI, or contracts.
2. Work on a feature branch and isolated Git worktree when parallel work is
   involved. Until platform automation exists, the project manager records
   ownership and assignments in `docs/governance/assignments.md`.
3. Keep changes within the assigned paths. Ask the project manager to integrate
   shared configuration changes after feature work is ready.
4. Run `uv run pre-commit run --all-files` and `uv run pytest` before handoff.
   Include documentation changes and build with `uv run sphinx-build -W -b
   html docs docs/_build/html`.
5. Request independent review against the exact commit SHA. The author cannot
   approve their own work. Until an approval registry exists, record review
   evidence in the pull request.
6. Do not claim release or lifecycle transitions without recorded evidence.

## Protected governance

Changes to mandatory policy, `.engineering/`, CI workflows, ownership rules,
approval requirements, security controls, and release gates require an
independent human review. A candidate workflow or candidate validator is not
independent evidence for the change that modifies it. Remote enforcement is
not configured by this checkout; see `docs/governance/bootstrap.md`.

## Engineering rules

- Python 3.11 or newer; use `uv` and the committed lockfile.
- Use Pydantic models for persisted or cross-component contracts.
- Use Pydantic AI if LLM agents are introduced; do not add another agent
  framework without an approved governance change.
- Run Ruff, Black, mypy, and pytest. Keep type checking strict.
- Never commit secrets, credentials, or private data.
- Document public interfaces, policy changes, and operational changes.
- Write documentation as a clear story: reader goal, important steps, then
  outcomes and evidence. Keep the story grounded in implemented behavior.
- Add a simple Mermaid data-flow diagram when a change crosses component,
  trust, persistence, workflow, or release boundaries. Label arrows with the
  data or event being passed, explain the diagram in nearby prose, and keep one
  diagram focused on one flow.
- Group separable phases with Mermaid `subgraph`s. Keep node and arrow labels
  short; use subgraph-to-subgraph edges for phase transitions so each group's
  internal layout stays clear. Do not increase global label font sizes to make
  a graph look larger.
- A successful Sphinx build is not a visual review. After changing a diagram,
  inspect its rendered HTML in a browser at desktop and narrow viewport sizes.
  Confirm every word is visible, nodes and arrows do not overlap, and narrow
  pages scroll the diagram instead of shrinking it. Revise the graph until it
  passes; report visual verification only when you have inspected the page.
- Preserve backward compatibility or document a migration and rollback plan.
