# Native tool verification

Deterministic tests for public web retrieval, source extraction, privacy, and
network boundaries. Default tests never contact an external site or model.

- `test_web.py`: Scoped URLs, normalization, links, sitemaps, chunks, hashes, robots, redirect/byte/request limits, and fixture lifecycle.
- `test_web_network.py`: Connection-time DNS/IP pinning, rebinding rejection, original TLS identity, proxy avoidance, and bounded wire/stream cleanup.
- `test_web_failures.py`: Deadline/error privacy, failed robots policy, unsupported responses, canonicalization, and exhaustion cases.
- `test_web_integration.py`: Real HTTP exchanges and cancellation on an ephemeral local fixture listener. The loopback connector exists only in tests, with no production private-network flag.

Run `uv run pytest tests/tools`. Select the local protocol tests with
`uv run pytest tests/tools -m integration`. Tests own and clean up their listener;
no unrelated server, database, container, or user data is touched.

[Parent guide](../README.md) · [Tool guide](../../app/tools/README.md) ·
[Instructions](../../AGENTS.md)
