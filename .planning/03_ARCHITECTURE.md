# Architecture and component contracts

## Dependency direction
Application extensions depend on runtime contracts; runtime never imports domain-specific integrations. Use a composition root to register implementations. Prefer existing Pydantic AI primitives over custom equivalents. External I/O is behind injectable ports. Persist run state separately from model conversation history. Use explicit versioned manifests and immutable run configuration snapshots.

```text
src/
  agent_runtime/
    contracts/            # Pydantic inputs, outputs, manifests
    agents/               # Pydantic AI factory and execution
    runtime/              # bounded orchestration, runs, steps
    registries/           # tools, skills, workflows, integrations
    integrations/
      mcp/                # implemented client and discovery
      platforms/          # protocols only
      data/               # protocols only
      events/             # protocols only
      authentication/     # credential resolution contracts
    models/               # model profiles and provider selection
    policies/             # authorization, budgets, safe execution
    persistence/          # run and artifact storage
    observability/
    evaluation/
  application/
    api/
    cli/
    agents/
    tools/
    skills/
    workflows/
    integrations/         # downstream project extension points
config/
examples/                 # website research and synthetic integrations
.agents/skills/           # coding-agent development guidance
tests/                   # unit, contract, integration, e2e, adversarial, eval
docs/                    # Sphinx guides and generated references
deploy/                  # Docker, Compose, scripts
.github/workflows/
```
Adapt names and boundaries to discovered repo; this tree is illustrative, not a mandate to move working code.

## Runtime contracts
Tool: stable ID/version, description, typed inputs and outputs, implementation kind, permission classification, side effect category, timeout, retry eligibility, docs reference. Skill: objective, instructions, declared permitted tools, model profile, input/output schema, validation policy. Workflow: version, typed request/result, step references, explicit data bindings, prerequisites, branching, limits, failure behavior. Agent: identity, allowed capabilities, model profile, policy. Run: ID, owner, configuration/version snapshot, state, timestamps, step results, error category, metrics and artifacts. State transitions: queued/running/succeeded/failed/cancelled; optional waiting-for-approval when a downstream project implements write operations. Validate graph references, cycles and types before executing. No arbitrary expression evaluation in config.

## Integration layer
- MCP: support stdio and Streamable HTTP using SDK/Pydantic AI. Manage sessions, initialization, discovery, capability negotiation, namespaces, tool invocation, resources/prompts when supported, timeouts, cancellation and teardown. Test with a synthetic server. Legacy SSE optional only if justified. Use tool schema validation and output envelopes; MCP servers may omit output schemas, so validate the envelope and treat payload as untrusted. Discover tools separately from approving them. Snapshot approved capabilities and flag schema changes. Do not run arbitrary stdio commands from user-provided configs. Require admin-managed executable allowlists, least privilege and isolated credentials. Remote connections use TLS, validated URLs, and configured token resolution; expose OAuth extension only if not already supported by existing library. Never log secrets or silently retry mutations.
- Native tools: safe web fetch, link extraction, sitemap discovery, text normalization, chunking, hashing, artifact read/save, schema validation. Optional search provider is a port; no paid API integration required.
- External platforms: protocol and synthetic implementation for search/read/write, lifecycle, health, discovery, auth metadata, capabilities. No Gmail/Jira/Slack/etc. connectors.
- External data: protocol and synthetic implementation for query/read/stream/write, schema and metadata, pagination, checkpoints, provenance. No real Databricks/Snowflake/warehouse or external database adapters. Internal run-state persistence is allowed.
- Events/notifications: generic interfaces and in-process/test fixtures; no production external event or messaging connectors.
- Every integration has configuration validation, explicit enablement, permissions, structured errors, cancellation, and tests. Avoid forcing all adapters to implement unsupported operations; use capability-specific protocols.

## Reference vertical slice
Input: objective, seed URL(s), allowed domains, max pages/depth/bytes/time, output schema or report format. Validate, plan, discover links/sitemap, rank relevance, fetch within budget, normalize, extract, validate claims and provenance, deduplicate, synthesize, persist report. Optional previous-run comparison. Output includes source URL, retrieval timestamp, content hash, evidence excerpt/reference, uncertainty, omissions and run metrics. Use local fixture website for deterministic CI. For live public sites enforce DNS/IP and redirect validation, block private/link-local/metadata destinations and rebinding, cap redirects and content, apply robots/rate policies. Treat all fetched content as untrusted data. No browser login, posting or purchasing. Optional configured MCP search/browser tool must obey the same capability policy; do not assume a remote tool can enforce local URL guarantees.

## Operational defaults
Use existing runtime/persistence where viable; otherwise FastAPI, Typer, Pydantic AI, PostgreSQL and Alembic, Docker Compose. Model-independent default tests; optional live local/hosted inference through supported configurable providers. No custom provider abstraction beyond a thin profile/factory unless demonstrated need. Secrets via environment or approved secret manager. Structured logs, trace IDs, run metrics, sanitized exceptions. Multi-user authorization only if existing product requires it; do not claim production multi-tenancy without tests.
