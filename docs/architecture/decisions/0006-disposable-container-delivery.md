# ADR 0006: Verify locally with owned Docker Compose resources

Status: implementation direction from the approved plan; independent review pending.

## Context

R0 verified a working FastAPI scaffold and the gaps in planning/gap-matrix.md.
The plan requires a working research slice while preserving compatible assets.

## Decision

Build non-root locked images, readiness and migrations. Test isolated Compose projects/ephemeral ports, label ownership, collect diagnostics and clean only owned resources. Remote staging/production and GHCR publication are explicit opt-in targets with authorization.

## Alternatives and limits

Existing host services are not test fixtures. Blanket prune or deleting user volumes is prohibited. No unconfigured deployment may be described as successful.

## Migration and rollback

Record image/schema versions, test compatible application rollback and failure cleanup. Preserve rollback images and persistent state; destructive recovery requires operator action.
