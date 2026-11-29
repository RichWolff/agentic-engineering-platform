# Agent Application Template — Implementation Plan

## Objective
Evolve the existing GitHub template into a reusable Python starter for agent applications. Preserve existing working infrastructure, add typed agent tools, skills, workflows, MCP connectivity and extension contracts, and ship one working website-research reference application. All scaffolding and initial code follow test-driven development (TDD).

## Start here
1. Give `AGENT_EXECUTION_PROMPT.md` to Codex in the existing template repository.
2. Read `01_DISCOVERY.md` and produce the required evidence-based audit before changing application code.
3. Review the gap analysis and implementation backlog in `02_RELEASE_PLAN.md`.
4. Use `03_ARCHITECTURE.md`, `04_TDD_AND_QUALITY.md`, `05_CICD_AND_DOCS.md` and `06_ACCEPTANCE.md` as delivery contracts.
5. Maintain `07_TRACKING.md` throughout delivery. Update it only with actual evidence.

## Boundaries
- No real third-party business-platform or external data-source adapters. Supply contracts, generators and synthetic test adapters only.
- Native public website retrieval and actual MCP client connectivity are in scope. Synthetic MCP server is used in default CI.
- Preserve existing compatible engineering standards. Proposed defaults are Python, uv, Pydantic, Pydantic AI, FastAPI, Typer, PostgreSQL, SQLAlchemy/Alembic, Ruff, mypy, pytest, Sphinx/MyST, Read the Docs, Docker Compose and GitHub Actions. Confirm current compatibility during discovery; avoid replacing working alternatives without an ADR.
- Do not add a visual workflow builder, multi-agent swarm, arbitrary code execution, real business connectors, or a custom general-purpose orchestration engine in V1.
- No production deployment or GitHub protection changes without authorization and configured target. Test deployment locally or in disposable CI.

## Status
Planning only. Existing repository has not been inspected because no repository URL or checkout was supplied to the planning conversation. All proposed gaps are hypotheses until discovery. No code, tests, documentation builds or deployments have been executed.

## Current execution evidence

R0 discovery and baseline are now recorded in [planning/tracking.md](../planning/tracking.md).
The original planning status above is historical input; follow the evidence ledger
for actual implementation/review status.
