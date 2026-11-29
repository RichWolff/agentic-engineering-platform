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
