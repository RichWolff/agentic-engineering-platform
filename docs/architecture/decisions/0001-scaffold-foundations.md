# ADR 0001: Small, explicit agentic project foundations

Status: proposed for independent review with this scaffold change.

## Context

A new team needs a running Python service and a common language for coding
agents before it needs an orchestration engine. Setup should not require a
paid model, a package installation from another project, or repo-local memory.

## Decision

Use Python 3.14+, FastAPI/Uvicorn, Pydantic contracts/settings, uv locking,
strict typing, tests first, and shared development role briefs. Keep canonical
skills in .agents/skills with thin client adapters. Use typed TaskSpec assignments
and deterministic offline handoff evaluations with explicit evidence limitations.
Optional Pydantic AI provider construction has no agent or request side effects.
External run history requires explicit user configuration and has no automatic
recall. External artifact storage returns typed references; AppSettings and
create_resources compose those adapters with optional model setup. The health
route remains independent of all optional foundations.

The structure and configuration are starting points to adapt. There are no
scaffold, layout, or rendered-site validators as shipping prerequisites. Sphinx
publishes the README guides that exist and tolerates folders without one. Use the PyData
theme with sidebar navigation, compact branding/utilities, task cards, and small
Mermaid subgraphs. Inspect actual browser rendering; builds are insufficient.

## Consequences and limits

The source is a scaffold owned by each derived project, not a package delivery
service. There is no agent scheduler, model judge, first application agent,
authentication, database, or automatic permission enforcement. Human reviewers
must verify declarations and separately approve protected changes. GitHub
settings, secrets, history access, backups, deployment, and publication remain
project-specific responsibilities.

## Adoption and rollback

New projects reset names, ownership, assignment evidence, and remote settings
using the setup checklist. Existing adopters inspect the diff and copy selected
source changes, rerun locked checks, and document data compatibility. To undo a
candidate change, revert its feature commits and sync the restored lockfile.
Disabling history stops new writes; retention cleanup and backup removal are
separate deliberate actions. No Git history rewrite or repository rename is needed.
