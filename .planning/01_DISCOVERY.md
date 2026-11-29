# Phase 0 — Discovery and gap assessment

## Audit checklist
Inspect and cite: repository layout and naming; template initialization and generated project behavior; Python versions, lockfiles, dependencies and package boundaries; AGENTS.md and development skills; existing native tools, skills, workflows, agent framework and registries; Pydantic schemas; MCP transports and configuration; external platform/data interfaces; model provider configuration; API/CLI; state and migrations; event/schedule hooks; logging and traces; test fixtures, coverage and evaluation suites; pre-commit, lint/type checks; GitHub Actions triggers, reusable workflows, required check names, permissions and environments; Dockerfiles, compose, health checks, migration, rollback and cleanup; docs, generated API/registry catalogs and Read the Docs; secrets and threat model; licensing, contribution and ownership; template upgrade strategy.

Inspect repository-level settings via read-only authorized GitHub tooling if available. Distinguish YAML from actual remote enforcement. Never infer a ruleset, environment approval or branch protection from files alone.

## Baseline
Record commit SHA, dirty state, tool versions, documented bootstrap commands and outcomes. Run existing lint/type/test/docs/build checks in isolated resources, without production credentials or live external integrations. Record tests collected and skipped, coverage if available, known failures and missing prerequisites. Use baseline failures to prioritize regression tests; preserve existing test intent.

## Required outputs
- Discovery report: current architecture, existing capabilities, reusable assets, evidence links, baseline and limitations.
- Gap matrix: requirement ID, current state, evidence path:line, target, gap, decision (preserve/extend/replace/defer), priority, dependencies, risk, proposed acceptance test, release.
- Backlog: small vertical stories with test-first acceptance criteria, estimates (ranges), dependencies and release assignment.
- ADRs: framework choice, orchestration approach, transport/security, persistence, deployment target, shared standards, generated-project lifecycle. Include rejected alternatives.

## Exit gate
All areas assessed or explicitly unknown; current baseline recorded; gaps traceable to requirements; no destructive changes; implementation ordering justified. Preserve working infrastructure by default. If the repo is missing or inaccessible, report it and do not pretend to audit.
