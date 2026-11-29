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
receive updates automatically by copying the template. Historical package tags
are migration references, not an ongoing package support commitment.

Use the committed uv.lock and review dependency/lockfile changes. CI runs
Gitleaks and pip-audit alongside code, test, documentation, and startup checks.
Those checks detect specific problems; they do not certify an application as
secure. Report only checks actually executed against the candidate commit.

## Runtime and development boundaries

The starter exposes process liveness at /health, OpenAPI at /openapi.json, and
interactive API documentation at /docs; / redirects to /docs. It has no login,
authorization layer, persistence, application LLM agents, or deployment perimeter.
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
