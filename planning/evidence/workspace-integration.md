# Approved workspace integration

The user explicitly approved the protected changes and AGENTS.md changes on
2026-11-29; the authorization and exact protected diff hash are recorded in
protected-approval.md.

- Implementation commit: `e91d91572f537e7ae81cd2d4024e64bf8261a2df`.
- Integrated branch: `feature/agent-application-plan`.
- Workspace: `/home/richardwolff/homelab/project_platform`.
- Previous workspace head: `e39f162`.
- Integration: clean fast-forward from the isolated implementation branch.
- Protected diff SHA256, recomputed from the exact implementation commit:
  `56bb2df255993a68c238ac2271f945da538fb0495b829dead0f17c72c2fc13ee`.
  This matches the review packet the user approved.

## Verification after integration

`uv sync --locked --all-groups` completed in the original workspace, including
installation of its own local application and agentctl entry point.

The workspace API/bootstrap/configuration/CLI/research regression selection
passed: **31 tests in5.28seconds**. `agentctl doctor` reports Python3.14 and no
implicit model selection. Actual HTTP startup, liveness, root navigation and
interactive docs passed using an owned ephemeral loopback process, which exited
cleanly. Strict Sphinx completed with no warnings in the workspace.

These checks verify installation and repository-relative behavior after the
fast-forward. The unchanged implementation retains the full prior379-test,
92.67% combined-coverage, Docker/PostgreSQL, deterministic-evaluation, security
and browser evidence in final-verification.md; those expensive checks were not
misrepresented as rerun here.

The workspace was clean after integration/verification. This final follow-up
commit adds delivery evidence only. No remote push, main merge, publication,
remote repository setting change or production deployment occurred.
