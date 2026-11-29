# Generated-project behavior

test_components.py creates separate temporary projects and runs the generated
tool, skill, workflow, agent and integration behavior tests. The SDK cases use
explicit TestModel calls, proving typed registration and tool invocation only.
No provider credentials, live web/MCP services, or business connectors are used.
The suite also checks refused conflicts/traversal/symlinks and partial-write
cleanup. Temporary output belongs to each test and is cleaned by pytest.

test_catalog.py prevents socket/process creation while building metadata,
compares deterministic references with actual manifests, and checks that output
does not follow symlink directories. The suite tests generation behavior; it does
not enforce downstream folder structure, README coverage or site appearance.

Run `uv run pytest tests/generation`. [Parent guide](../README.md).
