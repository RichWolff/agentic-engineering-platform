# Migration from the governance library

This repository is now a project scaffold. Create a new repository from its
contents; do not install it as a Python dependency. The historical `v0.0.1` tag
retains the old governance models for existing users. The current branch removes
`agentic_engineering_platform` imports and wheel metadata, so old callers must
remain pinned to that tag or migrate their own models explicitly.

The minimum Python version changes from 3.11 to 3.14. Install 3.14, discard the
old virtual environment, and sync the new lockfile. Quality-gate job membership
changes from package building to application startup; repository administrators
must check branch protection settings after adoption.

To roll back this conversion, revert the scaffold feature commit or select the
previous approved commit and its lockfile. Preserve historical ADRs as decision
history; old missing-platform-engine claims are superseded by this scaffold's
manual review workflow. No registry, sandbox, automatic path lease, or release
engine is promised. New project assignments start empty rather than inheriting
this repository's historical evidence.

The scaffold's CI job IDs are now `python-quality`, `application-tests`,
`documentation`, `security`, and `service-startup`. The aggregate `quality-gate`
remains the recommended required status. If repository rules require old
individual job names, update those requirements during integration. Shared
Ruff/Black pins match pre-commit, and hooks use Python 3.14. Local secret/session
exclusions preserve sanitized examples and versioned agent adapters. Historical
ADRs remain available as history; current policy lives in the scaffold guides.
