# CLI adapters

Translate `agentctl` commands into the same typed services and skills used by the
HTTP API. Keep business behavior in `app/workflows/`, `app/skills/` and adapters.
Require explicit external state paths. Never accept credentials in command-line
arguments or print exception values; use the shared categorized error boundary.
