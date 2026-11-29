# ADR 0005: Use SDK MCP transports and connection-time web safeguards

Status: implementation direction from the approved plan; independent review pending.

## Context

R0 verified a working FastAPI scaffold and the gaps in planning/gap-matrix.md.
The plan requires a working research slice while preserving compatible assets.

## Decision

Use the upstream MCP SDK for actual stdio/Streamable HTTP sessions with synthetic test servers. Stdio executables are administrator-owned definitions, HTTP requires TLS outside trusted local fixture composition, capabilities require namespaced allowlist and schema snapshots. Native public fetch validates and pins approved DNS targets at connect time and each redirect, with strict budgets.

## Alternatives and limits

A DNS preflight followed by ordinary hostname resolution permits rebinding. Discovering an MCP tool never approves it. Business/data connectors remain synthetic contracts only.

## Migration and rollback

Version approved capability snapshots; schema changes fail closed until the user updates configuration. No mutation retries, shell execution, server-instruction privilege escalation, or automatic sampling.
