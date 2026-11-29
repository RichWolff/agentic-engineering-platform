# Execution mandate for Codex

Act as a staff platform engineer and delivery lead. Work in the existing GitHub template checkout. Your assignment is to audit, plan and incrementally implement the agent application template described in the accompanying files. The template must itself obey every engineering standard it imposes on generated projects.

## Working rules
- Read repository AGENTS.md, contributor guidance, existing reusable workflow contracts and all plan files before acting. Do not assume the repository matches the proposed architecture.
- Begin read-only. Inspect git status, branch, remotes (redact credentials), repository structure, history, existing CI, tests, dependencies, docs, deployment and shared standards. Cite file paths and line numbers. Report unavailable evidence as unknown. Never overwrite user work or inspect secret values.
- Establish a baseline using existing documented commands in a safe disposable environment after the read-only inspection. Record exact commands, exit status and failures. Do not silently fix baseline failures or describe unexecuted tests as passing.
- Produce `planning/discovery-report.md`, `planning/gap-matrix.md`, `planning/implementation-backlog.md` and ADRs. Identify preserve/extend/replace/defer decisions, dependencies, risk, migration and rollback. If destructive changes, public release, production deployment, credentials, billing or remote settings are needed, stop that action for explicit approval; continue safe independent tasks.
- Implement ordered releases from the plan, adapting to verified gaps. Deliver vertical slices, not empty layers. Keep default CI deterministic and offline; optional live suites are explicitly separate. Avoid speculative abstractions.
- All new code, generators, config, migrations, CI behavior, documentation generators and deployment scripts must be test-first. Follow red/green/refactor. Record the red failure before implementation, then green evidence and refactor verification. Existing behavior changes require characterization tests first. Never manufacture a failing test retrospectively or weaken tests to pass.
- Use typed Pydantic data contracts at boundaries and Pydantic AI for model-driven agents/tooling. Prefer upstream framework features. Every tool, skill, workflow and integration has a stable ID, version, permissions, typed I/O, docs and tests.
- Use short-lived feature branches and small reviewable commits; do not push, merge, publish, tag, deploy externally or change remote settings without authorization. Follow repository policy if stricter.
- Do not invent live adapters. Build MCP client support (stdio and Streamable HTTP), synthetic MCP server, native public web tools and synthetic platform/data contracts only. Explicitly disable real external connectors by default.

## Delivery roles
Use separate subagents if your harness actually supports them; otherwise perform these as explicit sequential review passes. Product lead owns release scope and accepts evidence; architect owns ADRs; platform engineer owns runtime/CI; agent engineer owns skills and evaluations; security reviewer owns threat model/adversarial cases; QA owns independent verification; documentation reviewer owns examples and generated references. Review failures return to implementation and then independent retest. Do not claim independent agents ran if they did not.

## Completion report per increment
Provide scope, changed files, decisions, tests (red/green/refactor), coverage, evaluation outcomes, CI status, docs build, deployment/rollback evidence, known limitations, and next increment. Maintain `planning/tracking.md`. A release may be marked complete only when its acceptance criteria and applicable global gates have actual evidence. If blocked, document blocker and continue safe work where possible.

Start with the audit in 01_DISCOVERY.md. Do not implement before recording the baseline and gap analysis. Then proceed through the backlog using TDD; do not wait for approval of routine reversible local changes unless the repository instructions require it.
