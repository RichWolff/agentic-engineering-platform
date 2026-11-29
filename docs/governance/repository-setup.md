# Repository setup and manual controls

This scaffold includes local checks and GitHub Actions definitions. Each new
repository administrator must enable independent reviews, stale approval
invalidation, required `quality-gate`, CODEOWNERS review, and restrictions on
force push/deletion. A template copy does not inherit repository settings.

Assignments record owner, baseline SHA, paths, and acceptance criteria. These
manual records guide review; they do not enforce a filesystem sandbox. Review
approvals identify the exact final commit. Report only executed checks.

Read `.engineering/manual-controls.yaml` for remaining manual controls.
The recorded controls are manual responsibilities; no automated assignment
engine, filesystem sandbox, or policy installer is supplied.
Use a feature branch and isolated worktrees for parallel features. See
[operations](../operations.md), [project setup](../getting-started/create-project.md), and
[hosting](../hosting.md) for the service and documentation handoff.
