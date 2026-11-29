# Offline handoff evaluations

Assess a **declared** task handoff against TaskSpec. Evaluations check task
identity, allowed paths, acceptance coverage, artifacts, and required check
reports. They do not execute commands, inspect a diff, fetch artifacts, or run
an agent/model. A passing declaration can still be false; humans inspect evidence.

## Contents and use

- `models.py`: Typed submission, criterion, and result contracts.
- `evaluate.py`: Deterministic grader; every mandatory criterion must pass.
- `__main__.py`: JSON CLI, stdout only.
- [cases/](cases/README.md): Sanitized passing/incomplete regression fixtures.
- `rubric.md`: Human review dimensions beyond automatic checks.

Run `uv run python -m evals` to verify the synthetic suite (known good passes,
known bad fails). CI runs this separately from pytest. To assess a handoff:

```sh
uv run python -m evals --task .engineering/tasks/add-version.json --submission evals/cases/complete.json
```

Exit codes: 0 for pass, 1 for unmet criteria, 2 for unreadable/invalid input.
Default suite success means the regression expectations matched, not that an
agent implemented /version. Keep real reports outside the checkout.

[Parent guide](../README.md) · [Foundations guide](../docs/foundations.md)
