# Scaffold foundation behavior tests

Verify task/evaluation boundaries, provider setup without network calls, docs
repository identity, external history privacy, retention, and isolation, plus resource composition
and artifact storage. README publication tests ensure new folders do not need
a guide before docs can build.
Tests use synthetic fixtures and temporary directories; no model is invoked.

Run `uv run pytest tests/foundations`. Add failure and boundary tests before
changing behavior. The separate `uv run python -m evals` command checks the
labeled handoff regression suite; it does not replace these code tests.

[Parent guide](../README.md) · [Foundation guide](../../docs/foundations.md)
