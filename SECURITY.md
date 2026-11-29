# Security policy for the project scaffold

## Reporting a vulnerability

Do not put credentials, personal data, exploit instructions, or sensitive logs
in public issues, pull requests, agent prompts, or screenshots. Use this
repository's **Security → Advisories → Report a vulnerability** when private
reporting is enabled. If that option is absent, contact a repository maintainer
through an established private channel before sending sensitive details.

When creating a project from this template, enable GitHub private vulnerability
reporting and replace this policy's contact instructions with the new team's
actual private reporting channel. A template copy does not inherit repository
security settings or a staffed response process. No response SLA is promised.

Report the affected commit, Python/dependency versions, impact, minimal
reproduction, and proposed mitigation privately. Never include live secrets.

## Supported code and dependencies

This repository supplies source for a Python 3.14+ FastAPI application. Security
fixes are proposed against its current scaffold branch; derived projects own
their deployed code, dependency upgrades, and patch adoption. They do not
receive updates automatically by copying the template. Copying a scaffold does not create a package support commitment.

Use the committed uv.lock and review dependency/lockfile changes. CI runs
Gitleaks and pip-audit alongside code, test, documentation, and startup checks.
Those checks detect specific problems; they do not certify an application as
secure. Report only checks actually executed against the candidate commit.

## Runtime and development boundaries

The starter exposes process liveness at /health, OpenAPI at /openapi.json, and
interactive API documentation at /docs; / redirects to /docs. It has no login,
authorization layer, application LLM agents, or deployment perimeter.
Optional external run history is not connected to HTTP requests.
Use localhost for development. An ops team must define access control, TLS,
network exposure, process supervision, and logging before a shared deployment.
Health means the process answers HTTP, not that external services are ready.

Keep secrets in an appropriate external secret store or ignored local files.
An ignore rule cannot remove a file already committed; rotate exposed
credentials and coordinate incident response with the repository owner.
Shared agent configuration is versioned; machine-specific settings, local
credentials, and private session artifacts must not be committed.

Development agent roles, instructions, and assignment records do not enforce a
sandbox. Limit tool permissions at the agent runner/environment boundary.
If application agents are introduced, document their tool permissions, data
access, external effects, model/provider configuration, and failure behavior;
use validated contracts and test substitutes without production credentials.

## Review and operations

Security-sensitive changes include authentication, tool permissions, data
handling, agent instructions, ownership/approval rules, CI permissions, secret
and dependency scanning, and publishing controls. Require independent human
review against the final SHA. A changed workflow or validator cannot serve as
independent approval of its own authority. Record mitigation, migration, and
rollback where behavior or policy changes. Configure protected branches and
real CODEOWNERS in every derived repository; copying files does not enable them.


## Optional providers and history

Provider selection is explicit. Hosted SDKs require an explicit key; settings
mask/exclude it from repr/dumps. Only send keys to trusted endpoints, including
custom base URLs. Provider construction is tested offline, not live provider
quality or authentication. Never dump provider settings or environments into
history, logs, prompts, or handoffs. Optional dependencies need the same audits.

History defaults off and needs a user-owned absolute root outside checkouts plus
a project namespace. The adapter rejects checkout paths and existing symlink
escapes and writes UUID records atomically. It is not a sandbox against hostile
concurrent filesystem changes or a replacement for filesystem access control.
Known secret fields are redacted, but free text may contain private information;
callers must sanitize/minimize it. Only exception types are stored, not messages.
Records are pruned after a configurable 30-day default on writes or an explicit
purge; purge previews by default. Backups need separate retention. No automatic
recall, prompt injection, vector store, or agent instrumentation is provided.

Task/skill metadata and evaluator check reports do not execute shell commands or
grant permissions. An evaluation pass assesses declarations; independent review
must inspect actual evidence and approve the exact SHA separately.


## Generated artifacts

Artifact storage is separately opt-in at a user-selected external root/project.
The local adapter returns typed references and does not sanitize arbitrary file
contents. Callers must remove sensitive content before saving. Users own access
controls, backups, and deletion; history pruning never deletes artifacts. The
resource composition function creates no agent or model request, and the health
API does not capture requests in either store.
