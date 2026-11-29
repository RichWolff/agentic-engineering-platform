# Own and update a derived project

`uv run agentctl init DEST --name SLUG --template SOURCE` copies maintained source into
a new local Git repository. It refuses existing destinations, rejects escaping
source symlinks, replaces the application name and resets assignments. The
source `.planning/` request and `planning/` delivery evidence are intentionally
not copied. New GitHub repositories also need administrator setup described in
[repository setup](../governance/repository-setup.md).

A template copy inherits files, not future fixes, GitHub branch protection,
environment approvals, secrets, Pages hosting or Read the Docs configuration.
This checkout's GitHub template flag and branch protections were not enabled by
this implementation. There is no configured production target. No LICENSE file
is present; obtain the maintainer's licensing decision before redistribution.

## Upgrade safely

Record your template baseline SHA in the downstream project's own records. Add
an upstream remote only after reviewing the destination and access; fetch and
compare selected changes, then cherry-pick or port them on a feature branch.
Do not overwrite your application with a new scaffold copy. Review renamed
packages, dependencies, capability/schema versions, migration compatibility,
permissions, generated docs and CI check names. Run `make verify`, the generated
project smoke, container and PostgreSQL tests as applicable. Require independent
review of the exact resulting SHA before your team's authorized promotion.

## Application rollback and data recovery

Keep the previous tested image digest and a pre-migration backup. The local
controller only rolls back an image when schema heads match; it never performs
an automatic destructive downgrade or restore. Stop workers before checkpoint
recovery. For an incompatible schema, follow the explicit operator-approved
backup/restore procedure in the operations guide, preserve evidence and rerun
readiness before reopening access.

## Candidate change notes

The former health-only scaffold now includes a bounded cited-research example,
actual SDK agent/tool execution, a versioned registry, explicit state migrations,
MCP transports, native guarded public retrieval, synthetic ports, API/CLI,
manual schedule ticks, component generators, offline references/evaluations and
owned local deployment. Existing `/health`, `/`, `/docs` and optional storage
adapters remain available. Python stays 3.14+. Local application packaging adds
`agentctl`; it does not reinstate the removed governance platform package.
