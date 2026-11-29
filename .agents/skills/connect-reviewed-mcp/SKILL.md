---
name: connect-reviewed-mcp
description: Connect an explicitly selected MCP server, inspect schemas, and wire an approved tool into the application; use for MCP transport or adapter additions.
---

# Connect reviewed mcp

Read app/integrations/mcp/README.md and docs/application/security.md. Separate metadata discovery from execution authorization.

1. Write and run a failing local transport/permission/schema-drift test before adding behavior. Prefer the synthetic stdio or owned HTTP server.
2. Use MCPServerConfig: disabled by default, fixed admin stdio_profile IDs, or TLS endpoint plus explicit HTTP host allowlist. Credentials are environment variable references. Never accept executable argv from request/config or log tokens.
3. Run `agentctl mcp validate` and `agentctl mcp discover`. Review namespaced IDs, schemas, read/write effects and trust of the server. Record approved schema hashes separately; never auto-approve discovery.
4. Test approved, denied, changed-schema, timeout and cancellation behavior through the real SDK session, including shutdown. Do not retry unknown mutations.
5. MCP search returns untrusted candidate URLs only. Keep native URL/DNS/redirect/robots/byte guards for content retrieval; a remote browser is outside these local guarantees.
6. Update docs/catalog and run `make verify`. A changed security boundary requires independent human review against the final SHA.
