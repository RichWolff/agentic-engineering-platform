# External artifact storage

A small local-filesystem adapter for generated reports, files, and other outputs.
This folder contains code; users choose where the data lives outside Git.

`store.py` writes bytes or UTF-8 text under generated UUIDs and returns a typed
ArtifactRef with URI, media type, and size. Store that reference in a workflow
result or run-history output instead of embedding large files in memory.
Disabled storage writes nothing. Reads use an ID within the selected project.

Configure `SCAFFOLD_ARTIFACTS_ENABLED`, `SCAFFOLD_ARTIFACTS_ROOT`, and
`SCAFFOLD_ARTIFACTS_PROJECT`, or pass ArtifactSettings explicitly. See app/resources.py
for composition with history and optional providers. A future project can replace
this adapter with its object-storage client without changing workflow concepts.

Callers sanitize content; the adapter does not redact or encrypt arbitrary files.
Users own filesystem permissions, backups, and deletion. History retention never
deletes artifacts, which may be shared by multiple runs. Use a user-owned root;
path checks do not defend against hostile concurrent filesystem changes.

Run `uv run pytest tests/foundations/test_resources.py` for the storage/handoff example.

[Parent guide](../README.md) · [Setup](../../docs/foundations.md)
