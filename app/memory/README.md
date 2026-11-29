# External run-history adapter

This folder contains storage **code**, never runtime memory/data. HistoryStore
writes typed completed RunRecord JSON to `<external-root>/<project>/runs/`.
The user selects that root and namespace. Disabled history creates nothing.

`store.py` supplies an opt-in context manager for future task runners, atomic
writes, listing, and retention. It records JSON input/output, status, UTC times,
and only an exception's class name. Known secret keys are redacted recursively;
free text still needs caller review. It does not capture config or environments.
History is not curated knowledge and is never automatically recalled into prompts.

The `purge` CLI defaults to a preview: `uv run python -m app.memory purge`.
Add `--apply` to delete expired runs in the configured project. Retention defaults
to 30 days, also pruned on writes. Backups and access control belong to the user.
The external root must be user-owned; path checks are not a multi-user sandbox.

Run `uv run pytest tests/foundations/test_history.py`. All tests use temporary
external storage. See [setup and boundaries](../../docs/foundations.md).

[Parent guide](../README.md) · [Contracts](../contracts/README.md)
