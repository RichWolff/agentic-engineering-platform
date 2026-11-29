# Integration boundaries and synthetic extension examples

Integrations adapt explicit external capabilities without importing application
workflows. Runtime composition selects implementations; it does not require a
business-platform SDK or force every adapter to support every operation.

- [mcp/](mcp/README.md): Real official-SDK stdio and Streamable HTTP connectivity,
  with a local synthetic server and explicit per-tool approval.
- `contracts.py`: Lifecycle/health, search, read, write, query, stream, and event
  protocols plus versioned typed records and permission metadata.
- `synthetic.py`: In-memory SyntheticPlatform, SyntheticData, and InProcessEvents.
  These are synthetic fixtures, not real platform/data/notification connectors.
- `errors.py`: Stable error categories without raw values or remote exceptions.

To extend a project, implement only the protocols its source supports, provide
stable identity/version/capability/permission metadata, and register the adapter
through the project's composition root. Application inputs are validated records;
credentials and clients are injected separately. Default examples require explicit
enablement and have no network effects at import or construction.

Synthetic writes additionally require `allow_writes=True`, detect conflicting
idempotency keys, and mutate only owned in-memory records. Query filters are
exact JSON comparisons, not SQL or evaluated expressions. Stream cursors are
bounded-page offsets rather than production snapshot guarantees. The in-process
event publisher is bounded and deduplicates IDs; it sends no external messages.
These fixtures do not claim durable delivery or production authorization.

Run `uv run pytest tests/integrations` for contracts and real local MCP sessions.
The `integration` marker selects owned local protocol tests; no live third-party
service, model, or production credential is used.

[Parent guide](../README.md) · [Shared vocabulary](../../docs/architecture/ontology.md)
