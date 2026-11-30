# Current scaffold assignment

- **Implementation owner:** Codex, assigned by the scaffold implementation request.
- **Baseline:** `385c8e9eb4d4d897dbf95056b825c8a648230cdf`.
- **Scope:** root instructions/configuration; `.agents/`, `.claude/`,
  `.engineering/`, `.github/`; `app/`, `tests/`, `evals/`, `scripts/`, and `docs/`.
- **Acceptance:** remove the three requested scaffold/structure/site validators
  and their hooks/CI calls; retain standard CI and review records; publish existing
  README guides without requiring every folder to have one; provide explicit,
  opt-in memory/artifact/provider resource composition and usage documentation.
- **Status:** implemented on the scaffold feature branch; local checks complete;
  independent human review pending.
- **Review:** independent human approval of the final SHA remains required.
- **Rollback:** revert this feature's commits and restore their prior lockfile.

For a new project, replace this assignment with its own owner, baseline,
allowed paths, acceptance criteria, and review evidence. Review evidence belongs
in its PR; a template copy does not inherit completed work or approval.


## Agent application plan delivery

- Owner: Codex with separate architect, runtime, MCP, web/security and QA review passes.
- Baseline: f615f9d7f4442ed9cf93640e22499b735fdcb1a9; untracked .planning inputs preserved.
- Scope: .planning/, planning/, app/, tests/, evals/, config/, examples/, deploy/,
  migrations/, scripts/, docs/, root metadata/instructions, .agents/, .claude/,
  .engineering/, and .github/. Shared configuration is integrated by the root owner.
- Acceptance: .planning/06_ACCEPTANCE.md; actual evidence in planning/tracking.md.
- Work: feature branches and isolated worktrees for implementation agents.
- Review: independent exact-SHA review pending; no remote publication/settings change.
- Rollback: restore prior source/lock; preserve all external storage and user volumes.


## Documentation navigation order

- Owner: Codex, following the user's explicit navigation order request.
- Baseline: f376ac83d394f72a0e63bb909432c49ff683c1a9.
- Branch: feature/docs-navigation-order; no parallel work.
- Scope: docs/index.rst, docs/README.md, and this routine assignment record.
- Acceptance: Start here → Architecture → Build & operate → Governance decisions
  → ADRs; retain every page and group ADR0001–0008 together. Strict Sphinx and
  desktop/narrow sidebar inspection precede publication.
- Validation: strict Sphinx passed; rendered sidebars inspected at1440px and
  390px with all five captions in order and all eight ADR links retained.
- Policy/approval controls are unchanged.


## Live LLM provider quick start

- Owner: Codex, assigned by the user's provider onboarding request.
- Baseline: `3365120ffc3ffb19e74e932207a1a1504a350523`.
- Branch: workspace is on `main`; local Git metadata is read-only, so a feature
  branch could not be created.
- Scope: `README.md`, `docs/README.md`, `docs/application/`, and this assignment.
- Acceptance: document copyable, explicit setup for Ollama, OpenAI, and Claude
  via Anthropic API; show the fastest supported CLI path to interact with the
  bounded research agent; explain expected output and live/offline distinction.
- Validation: strict Sphinx HTML build passed. No diagrams or UI changed, so
  browser layout inspection was not applicable.
- Review: independent human review of the final SHA remains pending.
- Rollback: revert the documentation commit.


## Local provider catalog and CLI selection

- Owner: Codex, assigned by the user's multi-provider selection request.
- Baseline: `3365120ffc3ffb19e74e932207a1a1504a350523`.
- Branch: workspace is on `main`; local Git metadata is read-only, so a feature
  branch could not be created.
- Scope: `.env.example`, `.gitignore`, `app/config/`, `app/commands/`,
  `tests/engineering/`, `docs/application/`, `docs/foundations.md`, folder guides,
  and this assignment.
- Acceptance: load a git-ignored `.env` catalog with multiple configured models
  per provider, allow workflow CLI provider/model selection, show configured
  model IDs in provider-selected help, preserve offline/no-default behavior,
  and keep credentials out of command arguments and output.
- Validation: initial catalog tests failed because the loader did not exist;
  provider-help test failed because Click's built-in eager help ran before the
  provider option. After implementation, 16 config/CLI tests passed with the
  unrelated MCP stdio timeout test deselected. Ruff, Black, Mypy and strict
  Sphinx passed. `.env` ignore behavior confirmed with `git check-ignore`.
- Review: independent human review of the final SHA remains pending.
- Rollback: revert this change; preserve and do not inspect user `.env` files.


## Direct model chat CLI

- Owner: Codex, assigned by the user's direct chat command request.
- Baseline: `3365120ffc3ffb19e74e932207a1a1504a350523` plus the current
  uncommitted provider catalog work in this workspace.
- Branch: workspace is on `main`; local Git metadata is read-only, so a feature
  branch could not be created.
- Scope: `app/commands/`, `app/cli.py`, `app/README.md`,
  `tests/engineering/`, command folder guides, and root/application usage
  documentation.
- Acceptance: add a `chat` command that sends prompts directly to the selected
  configured provider/model, supports one-shot and interactive messages without
  invoking a workflow or granting tools, keeps conversation only in process,
  and has deterministic offline coverage.
- Validation: initial chat tests failed because the command/module did not exist.
  After implementation, 19 CLI/config tests passed with the known local MCP
  stdio timeout test deselected. Ruff, Mypy and strict Sphinx passed; changed
  Python files passed Black.
- Review: independent human review of the final SHA remains pending.
- Rollback: revert the chat command and related docs/tests.
