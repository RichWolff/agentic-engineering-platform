# Connect an explicitly selected MCP server

MCPClient uses the official `mcp` 1.x SDK for real stdio and Streamable HTTP
sessions. It negotiates initialization/capabilities, discovers tools, validates
approved calls, and closes owned connections. It creates no application agent,
does not import server instructions into prompts, and offers no model sampling.

## Public interfaces

- `contracts.py`: MCPServerConfig, AdminCommand, DiscoveredTool, ToolEnvelope,
  SessionPort, and the re-exported safe IntegrationError.
- `client.py`: MCPClient async context manager, `discover()` and `call()`.
- `synthetic_server.py`: Owned echo/slow-echo/PID fixtures over either transport.

The configuration defaults disabled. Stdio configuration selects a profile ID;
trusted composition maps that ID to an absolute executable and fixed arguments.
No request/config field supplies a command, shell, or arbitrary executable argv.
Do not put secrets in executable arguments. The SDK inherits only its limited
standard environment; production process isolation belongs to the deployment.

HTTP connections require HTTPS and a constructor-supplied host allowlist. Tokens
are resolved by an environment-variable name or injected CredentialResolver and
are never embedded in configuration URLs, snapshots, errors, or metadata. The
constructor-only `allow_loopback_http=True` exception is limited to numeric
loopback addresses for owned local fixtures. It is not a configuration field.
HTTP proxies/environment credentials are not inherited; SDK redirects stay within
the endpoint origin. Keep server configuration and credential references under
administrator control, rather than accepting them from an untrusted HTTP request.

## Discover, review, then call

`discover()` returns namespaced IDs such as `reference.echo` and a canonical
SHA-256 descriptor hash. Metadata includes input/output schema, description,
version, and unknown side effects. Remote annotations do not grant permission.
Discovery never approves tools and never invokes an application capability.

An operator reviews a descriptor and supplies `approved_tools={tool_id: hash}`
when composing a client. `call()` refreshes discovery and requires that exact
approved hash before validating arguments and invoking the remote tool once.
Changes to names, schemas, descriptions, or annotations require a new approval.
A server can still change implementation without changing metadata; a hash is
not remote attestation. Only connect servers whose operators you trust.

Declared output schemas are validated; when a server omits one, only the typed
MCP envelope is validated. All payloads remain untrusted data. Remote `$ref`
lookups are rejected. V1 accepts a conservative JSON-Schema subset: actual
`pattern`/`patternProperties`, uniqueItems=true, dynamic/recursive references,
$id/anchor namespaces, and legacy dependencies/additionalItems are rejected
before approval. Properties named type/pattern and literal const/default/enum
maps remain data, not schema keywords. Safe acyclic local JSON-pointer $refs
are expanded within a 128-schema-node, 24-level budget. Combinator lists allow
at most eight branches; enums allow at most 64 values. Full-root schema syntax
is validated once after that inspection.

Application JSON has independent work limits: 1024 nodes, depth 32, at most 128
entries per collection, and 128 KiB aggregate string/key characters (or the
smaller configured payload limit), before serialization and schema evaluation.
Encoded bytes, catalog tools/cursors, and operation deadlines remain bounded.
These restrictions deliberately reject some otherwise valid MCP schemas; they
prevent untrusted regex or expanding schema work from blocking the event loop.
Do not replace them with a regex thread timeout: Python regex can retain the GIL. There are no application-level mutation
retries. Tool-reported errors become a generic failed envelope; exceptions use
safe IntegrationError codes and never echo raw headers, arguments, or errors.

```{mermaid}
:zoom:

flowchart TB
accTitle: An approved MCP tool is selected from untrusted discovery metadata
accDescr: Trusted transport configuration opens an SDK session. Discovery produces schemas and a hash; explicit saved approval is checked before typed invocation and a bounded result.
  subgraph connection["1. Connect"]
    direction LR
    profile[Trusted profile] -->|SDK session| server[MCP server]
  end
  subgraph discovery["2. Discover"]
    direction LR
    schema[Tool schemas] -->|canonical JSON| hash[Descriptor hash]
  end
  subgraph invocation["3. Call"]
    direction LR
    approval[Saved approval] -->|typed arguments| result[Tool result]
  end
  connection -->|untrusted metadata| discovery
  discovery -->|matching saved hash| invocation
```

The application supplies approvals separately from remote data. Tool output,
server text, and fetched pages cannot add approvals. A dedicated task owns SDK
cancel scopes so transport failure cannot cancel a caller's unrelated workflow.
Exiting the client closes its SDK session, HTTP client, and owned stdio process.
Payload/time quotas are application limits, not a hostile-process memory/CPU
sandbox. Use OS/container isolation for process resource enforcement. MCP remote
web/search tools do not inherit native URL guarantees; validate returned URLs
before native retrieval and require a trusted server-side fetch policy.

## Run the local synthetic server

For stdio, trusted composition can use this fixed profile:

```python
from pathlib import Path
import sys

from app.integrations.mcp.contracts import AdminCommand, MCPServerConfig
from app.integrations.mcp.client import MCPClient

config = MCPServerConfig(
    id="reference", transport="stdio", stdio_profile="synthetic", enabled=True
)
commands = {
    "synthetic": AdminCommand(
        Path(sys.executable), ("-m", "app.integrations.mcp.synthetic_server")
    )
}
# In an async function:
# async with MCPClient(config, command_profiles=commands) as client:
#     descriptors = await client.discover()  # review/save hashes separately
```

For a separate owned HTTP fixture, choose an unused port:

```sh
uv run python -m app.integrations.mcp.synthetic_server --transport http --port 8768
```

It binds only 127.0.0.1, serves MCP at `/mcp`, and exposes `/health` for fixture
startup. `--token-env NAME` enables a static synthetic bearer-token test middleware;
it is not a production identity service. Default CI launches/reaps its own server
and never connects to a business platform. Never write logs to MCP stdio stdout.

Run `uv run pytest tests/integrations -m integration` for real local transport,
auth, deadline, and process-cleanup tests; `uv run pytest tests/integrations`
includes deterministic policy and synthetic-port cases. The public client exposes
tool discovery/call; resources/prompts are negotiated metadata and future SDK
extension points, not automatically consumed capabilities.

Migration: this is an additive version-1 contract. Disabling a server stops new
connections; closing sessions touches only owned resources. Removing the modules
and their explicit registrations rolls back connectivity without deleting data.

[Parent guide](../README.md) · [Tests](../../../tests/integrations/README.md)
