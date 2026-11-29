# Integration contracts and owned protocol verification

- `test_mcp_policy.py`: Default denial, schema snapshot drift, JSON validation,
  namespaces, endpoint/executable selection, byte/catalog/depth/pagination limits,
  credential references, cancellation, safe initialization/teardown failures.
- `test_mcp_transports.py`: Real stdio and authenticated Streamable HTTP against
  the owned synthetic SDK server. Tests initialize, discover, call, time out,
  reject invalid auth, and verify process shutdown in `finally` cleanup.
- `test_synthetic_server.py`: Typed fixture tools and local CLI/auth composition.
- `test_synthetic.py`: Capability-specific synthetic lifecycle, search/read/write,
  query/stream checkpoints, idempotency, health, and bounded local events.

`uv run pytest tests/integrations` needs no credentials, model, Docker, or live
third-party service. Real local sockets/subprocesses use the `integration` marker
and remain part of default offline verification. Test processes bind numeric
loopback, use temporary ports/diagnostics, and clean only their own processes.
No blanket Docker/network cleanup or production records are used.

New behavior starts with a failing public-outcome test. Synthetic fixture
results demonstrate contracts and orchestration, not live model quality.

[Parent guide](../README.md) · [Implementation](../../app/integrations/README.md)
