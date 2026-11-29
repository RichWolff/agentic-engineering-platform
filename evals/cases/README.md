# Synthetic handoff cases

complete.json is a passing declaration for the example add-version task.
incomplete.json intentionally changes an unauthorized file and omits evidence.
All references use `fixture:` and both cases set synthetic=true. The claimed
files/checks are examples, not files created or checks run by an agent.

Add regression cases when the rubric learns a meaningful failure mode. Run
`uv run python -m evals` and `uv run pytest tests/foundations/test_tasks_evals.py`.
Use only sanitized fixtures; real transcripts and reports stay outside Git.

[Parent guide](../README.md)
