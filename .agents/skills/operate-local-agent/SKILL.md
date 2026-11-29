---
name: operate-local-agent
description: Build, deploy, inspect or roll back this application on an explicitly authorized local Docker target; also review release/security evidence.
---

# Operate local agent

Read deploy/README.md, docs/application/operations.md and SECURITY.md. This procedure grants no remote deployment, settings, publishing or production authorization.

1. For controller changes, write a failing ordering/ownership/failure test first, then verify actual disposable Docker behavior. Use UUID ownership labels and unique Compose projects; never prune unrelated resources.
2. Build locked non-root images and identify the exact local sha256 image. Inspect security scans, SBOM, migrations, offline evals and exact-SHA independent review evidence.
3. Use `python -m deploy.local` with an explicit external control root, project and image digest. Acquire the controller lock, preserve state/backups and observe readiness. Absent target is not a successful deployment.
4. On failure, retain diagnostics and attempt only schema-compatible application rollback. Never downgrade/restore the DB or delete user data automatically. Stop the failed worker before explicit checkpoint recovery.
5. Run `make verify` plus applicable container/PostgreSQL tests. GHCR promotion is a separate opt-in manual workflow requiring configured protections and explicit authorization; local success is not publication evidence.
