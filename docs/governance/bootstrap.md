# Release 0.0 bootstrap operations

This checkout establishes local engineering controls. The default branch is
`main`; use `feature/<issue>-<short-name>` branches and `git worktree add`
for isolated concurrent features. Keep one coding owner per feature and avoid
overlapping paths. The parent/project manager maintains assignments in
`assignments.md`, coordinates shared files, and integrates only reviewed SHAs.

Install with `uv sync --locked --all-groups`, then run `uv run pre-commit run
--all-files`, `uv run pytest`, and `uv run sphinx-build -W -b html docs
docs/_build/html`. CI runs the corresponding quality, test, docs, security,
and package checks. Gitleaks and dependency review are configured in CI.

## Local versus remote enforcement

The checkout has no configured remote, so branch protection, required status
checks, CODEOWNERS enforcement, GitHub Actions execution, and Read the Docs
publication cannot be verified or enabled here. CODEOWNERS is advisory until
repository settings require review. Repository administrators must enable
branch protection for `main`, require the aggregate `quality-gate`, require
independent review, dismiss stale approvals, and restrict force-push/deletion.
Connect the repository to Read the Docs and configure versioned builds.

Temporary exceptions and their manual compensating procedures are recorded in
`.engineering/bootstrap_exceptions.yaml`. Close each record only after its
expiration condition is demonstrated and an independent authority approves.

## Release evidence

Do not fabricate unavailable checks. For each release record the version,
previous approved governance version, candidate and feature SHAs, approvals,
executed checks and results, security and package results, artifact digests,
self-adoption assessment, exceptions, limitations, migrations, and authorized
approvals. The release evidence contract is `ReleaseEvidence` in the package.
