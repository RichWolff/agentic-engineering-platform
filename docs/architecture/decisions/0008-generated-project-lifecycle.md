# ADR 0008: Keep template copies independent and upgrades explicit

Status: implementation direction from the approved plan; independent review pending.

## Context

R0 verified a working FastAPI scaffold and the gaps in planning/gap-matrix.md.
The plan requires a working research slice while preserving compatible assets.

## Decision

Generate an independently owned application with configured metadata, component examples and tests. Provide semantic template version and manual review/cherry-pick upgrade guidance; no automatic future policy inheritance. Preserve generic module names for compatibility.

## Alternatives and limits

Publishing a central runtime/CI package is deferred until multiple real users justify extraction. Do not invent a project license or change GitHub settings automatically.

## Migration and rollback

Generate into a new destination only; refuse overwrites, traversal or secrets. Users select licensing/ownership/deployment. Rollback restores the prior generated project commit/lock while retaining external data.
