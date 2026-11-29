# R3 integration evidence

Owner: framework/MCP integration agent. Isolated worktree `/tmp/agent-mcp-integrations`,
branch `feature/mcp-integrations`, verified R1 baseline `557db02`.
Scope: app/integrations, tests/integrations, new local folder guides, this evidence.
No shared root configuration, CLI/API, remote settings, or real business connector edits.

## R3.1–R3.3: real MCP and capability controls

RED: `uv run pytest tests/integrations/test_mcp_policy.py -q` exited 2 because
app.integrations did not exist. The tests already described namespaced discovery,
explicit approval, drift denial, valid typed invocation, and argument rejection.

GREEN after minimal contracts/client: five tests passed. Real transport RED:
`uv run pytest tests/integrations/test_mcp_transports.py -q` exited 2 because
synthetic_server was absent. Added the official SDK synthetic stdio/HTTP server.

The first operational run passed real stdio discovery, echo, and child-process
reaping, but HTTP fixture startup failed because its health route redirected;
corrected the actual fixture route. A timeout exposed raw SDK ExceptionGroup on
teardown. Wrote `test_transport_cleanup_cannot_expose_raw_error`, observed RED
with a raw private-placeholder RuntimeError, then implemented safe teardown.
Authenticated HTTP then exposed SDK cancel scopes cancelling the caller during
401 negotiation. A dedicated owned SDK session task isolates those scopes and
retains cancellation/error categories; the existing auth regression passed.

`test_non_json_arguments_fail_as_input_before_invocation` then failed (exit 1):
NaN arguments were categorized invalid_output instead of invalid_input. Corrected
that public request boundary and retained no-invocation assertion.

Further focused cases cover denial, malformed schemas, external schema references,
missing output schemas, output validation, namespace collisions, catalog depth/
size/cursor limits, output bytes, unsafe endpoints, config-only executable IDs,
secret references, initialization/discovery failures, and caller cancellation.
No server instructions or sampling model are supplied to the SDK.

## R3.4: synthetic extension contracts

RED: `uv run pytest tests/integrations/test_synthetic.py -q` exited 2 because
app.integrations.contracts was absent. Implemented separate lifecycle, health,
search, read, write, query, stream, and event protocols plus explicitly synthetic
in-memory adapters. No live platform, data, notification, or database connector
was added. Synthetic writes are opt-in and idempotent; query predicates do not
evaluate SQL/code; events are bounded and only in process.

## Final focused verification

- `uv run pytest tests/integrations --cov=app.integrations --cov-report=term-missing --cov-fail-under=90 -q`: **44 passed**, **96.41%** combined line/branch coverage; gate passed.
- `python -m mypy app/integrations tests/integrations`: success, 12 source files.
- Whole-worktree `uv run pytest --cov=app --cov-report=term-missing -q`: **111 passed, 1 container test deselected by documented default**, **93.15%** combined coverage.
- Whole-worktree `uv run mypy`: success, 58 source files; `uv run ruff check .` passed.
- `uv run pre-commit run --all-files`: standard hooks passed.
- `python -m ruff check app/integrations tests/integrations`: passed.
- `python -m black --workers 1 app/integrations tests/integrations`: formatted; regression remains green.
- Strict Sphinx: `SPHINX_STRICT=1 python -m sphinx -W -b html docs docs/_build/html` passed.
- Chromium at 1440px and 390px rendered the published MCP folder guide with no Mermaid syntax errors, clipped labels, or page overflow; narrow graphs scroll. Inspected desktop and both narrow scroll extremes. Screenshots are ignored docs/_build/review/mcp-*.png artifacts; this is author visual inspection, not independent approval.

Actual local sessions use official mcp 1.30.0 and no paid model, live remote
server, real credential, or external business/data source. Synthetic test tokens
are placeholders. Per-test owned processes and diagnostics are cleaned in finally;
stdio process PID is confirmed gone after the client context exits.

## Limits and integration handoff

Root composition registers descriptors and owns CLI/catalog wiring (R3.5).
Approvals are administrator-owned maps from namespaced ID to full descriptor
hash; this agent has not approved remote capabilities. Metadata hashes are not
attestation of a remote implementation. An absent output schema validates only
the envelope. Payload/depth/deadline quotas are not an OS process sandbox, and
JSON-schema semantics still require operator review. Remote web tools cannot
claim native URL-policy guarantees. Resources/prompts remain negotiated metadata
and SDK extension points; only tool discovery/call is exposed here.

Root integration must rerun full regression and the integrated documentation
build/review, and obtain independent review before claiming release status.
No integration, release, or independent approval is claimed by this agent's tests.
