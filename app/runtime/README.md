# Explicit runtime helpers

Versioned capability metadata, selected SDK tools, safe failure categories, and
a small bounded step helper for application-owned workflows. This is not a
configuration language or an arbitrary plugin loader.

`registry.py` separates discovery from tool permission checks. IDs/versions are
explicit; duplicate or ambiguous versions and SDK schema drift are rejected.
Qualified IDs use dots, while SDK tool names replace dots with double underscores.
`errors.py` exposes stable categories without adapter exception messages.

The Pydantic AI factory lives in app/agents/factory.py. It uses these explicit
tools and the existing provider factory; no hosted model or tool is selected
implicitly. Code tests use TestModel and require no credentials or paid calls.

Run `uv run pytest tests/runtime tests/agents/test_factory.py` and strict mypy.
State/checkpoint persistence is separate from legacy completed-run history.

[Parent guide](../README.md) · [Contracts](../contracts/README.md)
