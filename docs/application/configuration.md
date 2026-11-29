# Select models, state and MCP dependencies

Start with `config/application.example.toml` and `uv run agentctl doctor`. Nothing selects
a hosted model automatically. Pass a nonsecret TOML file with `workflow run
--config FILE` or set `AGENT_CONFIG` for the HTTP service. Fixture mode ignores
host model/database credentials and uses bundled pages, TestModel and local state.

## Models and profiles

Install optional SDKs with `uv sync --locked --group models`. ModelSettings supports
`openai`, `anthropic` and `openai-compatible`; every selection needs an explicit
model. Hosted providers need `SCAFFOLD_MODEL_API_KEY`. Compatible endpoints need
an explicit `SCAFFOLD_MODEL_BASE_URL`. A keyless compatible endpoint uses a
nonsecret sentinel instead of silently reading a host OpenAI key.

```sh
export SCAFFOLD_MODEL_PROVIDER=openai-compatible
export SCAFFOLD_MODEL_MODEL=your-local-model
export SCAFFOLD_MODEL_BASE_URL=http://127.0.0.1:11434/v1
uv run agentctl workflow run --state-root /absolute/user-owned-state \
  --seed https://example.com/ --objective "Find service details" --use-model
```

Choose a named profile with top-level `research_profile = "local"` and
`[profiles.profiles.local.settings]` in TOML. Provider construction sends no
request; only explicit model execution does. Credentials remain environment
values, excluded from model repr/serialization. TOML rejects inline API keys,
database URLs, bearer tokens and authorization values. Never dump settings.
Optional live-model quality, latency and token baselines must be established
separately; deterministic doubles are not provider authentication evidence.

## External storage

`--state-root` / `AGENT_STATE_ROOT` is an explicit absolute external root. The
reference service uses `research/state.sqlite3`, `research/runs/` and
`research/artifacts/` below it. Histories and artifacts may be configured to
separate external roots through AppSettings. History defaults off in the base
settings; choosing the research service explicitly enables its local stores.

`SCAFFOLD_STATE_ENABLED=true` plus `SCAFFOLD_STATE_DATABASE_URL` selects an explicit
PostgreSQL URL (psycopg) for live service state; keep credentials in the environment.
Alternatively set state root/project. Model conversation memory and curated
knowledge are not automatically stored or recalled. No `data/` or `memory/`
content belongs in Git. Users own storage permissions, backup, retention and
artifact deletion. History pruning never deletes artifacts.

## MCP: discover, review, approve

The actual SDK client supports stdio and Streamable HTTP. Config names an
admin-managed stdio profile; it cannot supply executable argv. The bundled fixed
profile is `synthetic`. HTTP requires TLS and an explicit host allowlist. Local
plain HTTP is a trusted test-fixture constructor option, not request configuration.
Token fields name an environment variable, never its value.

1. Copy `config/mcp-synthetic.json` to an operator file and explicitly enable it.
2. Run `uv run agentctl mcp validate FILE`, then `uv run agentctl mcp discover FILE`.
3. Review the tool ID, schema hash, semantics and server trust. Store approvals as
   an explicit JSON mapping from namespaced IDs to their reviewed schema hashes.
4. Run `uv run agentctl mcp test FILE server.tool --arguments ARGS.json --approvals APPROVED.json`.

Discovery does not approve execution. Drift, unknown permissions and unsupported
expensive schemas fail closed. V1 rejects regex, recursive/dynamic schemas and
some legacy JSON Schema constructs; see the MCP folder guide.

Optional research search uses top-level `[search]`: `tool_id`, `schema_hash`,
`allowed_http_hosts`, and `[search.server]` MCPServerConfig. It calls only the
approved tool with `{objective: ...}` and requires structured `{urls: [...]}`
output. Native retrieval still validates every returned URL. Without search,
reports explicitly describe seed/link/sitemap discovery. A remote browser's
network guarantees are separate; this starter does not execute browser logins.
Run recovery with the same config (`runs resume ... --config FILE`); selection
or version drift is rejected rather than silently changing the original run.
