# Runtime contract and execution tests

Deterministic tests for capability versions, tool schema/permission selection,
and bounded execution. They use explicit Python callables and local state;
there is no live model or arbitrary configuration expression evaluator.

Run `uv run pytest tests/runtime tests/agents/test_factory.py`.
Keep failure, cancellation, budget, and checkpoint-recovery coverage alongside
success cases when adding a runtime behavior.

[Parent guide](../README.md)
