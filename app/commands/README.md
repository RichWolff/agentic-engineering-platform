# CLI adapters

Translate `agentctl` commands into the same typed services and skills used by the
HTTP API. `workflow run` selects a model for bounded research; `chat` sends
direct messages without workflow tools or persistence. Both use provider/model
choices from the local `.env` catalog, and provider-specific help lists configured
IDs. Keep business behavior in `app/workflows/`, `app/skills/` and adapters.
Never accept credentials in command-line arguments or print exception values;
use the shared categorized error boundary.
