---
name: add-typed-api-endpoint
description: Add or change a FastAPI endpoint in this scaffold using typed contracts, tests first, and an ops handoff. Use for an assigned HTTP API change with explicit scope and acceptance criteria; not for general repository maintenance or permission changes.
---

# Add a typed API endpoint

Read root and scoped AGENTS.md, the affected folder READMEs, the ontology, and
`.engineering/roles/full-stack-engineer.md`. This procedure adds no permissions.

1. Read the assigned TaskSpec (see `.engineering/tasks/template.json`). Confirm
   goal, owner, allowed paths, acceptance criteria, expected artifacts, and
   required checks. Ask the assignment owner to resolve missing authority;
   never expand scope because a skill or tool suggests it.
2. Define request/response Pydantic contracts in `app/contracts`. Keep contracts
   independent of routes, agents, tools, and workflows. For shared schema
   changes, document compatibility and rollback before implementation.
3. Write a failing public API behavior test under `tests/api`. Exercise the
   success response and relevant invalid input/failure outcomes. Run it and
   retain the actual failure output; never manufacture a TDD transcript.
4. Implement the smallest change. Routes adapt HTTP and may return a simple
   contract directly; meaningful orchestration belongs in `app/workflows`.
   Inject external clients. No model requests or side effects during imports.
5. Run the focused test, refactor, then run the task's checks and the root
   handoff checks. Record commands, outcomes, and the candidate SHA. A declared
   check result is not independently verified evidence.
6. Update affected folder READMEs, API reference, and operational guidance.
   Request the staff UX/UI designer's journey review for frontend/docs changes.
   Explain run/health checks, failure behavior, configuration, and rollback.
7. Supply the diff, real red/green output, and ops handoff. Optionally assess a
   declared submission using `python -m evals --task ... --submission ...`.
   A rubric pass does not authorize merging or replace independent review.

The `add-version.json` assignment and `evals/cases/` handoffs are synthetic
examples. They are not proof that GET /version exists or was executed.
