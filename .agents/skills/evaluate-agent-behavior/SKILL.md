---
name: evaluate-agent-behavior
description: Add a deterministic agent evaluation dataset or rubric for tools, claims, policy or recovery.
---

# Evaluate agent behavior

Read evals/README.md and app/agents/README.md. Separate handoff declaration assessment from actual application behavior.

1. State the measurable failure and add a failing evaluator test or controlled failing case before implementation. Record the observed RED.
2. Version synthetic cases and expected criteria. Include positive, missing/conflicting data, malicious content, unsupported claims, denied tools and resource bounds as appropriate.
3. Use real Pydantic AI TestModel/FunctionModel and injected local adapters. Assert schema validity, exact quote/source support, tool arguments, unauthorized call count, task completion and usage. Never treat a mock as live-model accuracy.
4. Persist sanitized result/metrics as external artifacts, with dataset/version and limitations. Keep live inference separately opt-in; no paid calls during default checks.
5. Run `uv run python -m evals` and `make verify`. Review evaluator changes independently; a passing rubric is not a permission grant.
