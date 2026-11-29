# Add one component

Choose the entity by its responsibility, then generate a working small example:

```sh
uv run agentctl scaffold tool normalize-text --root .
```

Use `tool`, `skill`, `workflow`, `agent` or `integration`. The generator refuses
existing targets, traversal and symlink escapes before writing. It creates typed
code, a behavior test and documentation. Tool/agent examples perform an actual
registered SDK call with TestModel; integrations remain synthetic. Adapt the
example to the failing behavior test for your assigned change.

| Entity | Place behavior | Reason |
| --- | --- | --- |
| Tool | `app/tools/` | One typed callable and explicit side effects |
| Skill | `app/skills/` | Reuse a bounded procedure without requiring a model |
| Agent | `app/agents/` | Use a model only when the task needs it; explicit tools and budgets |
| Workflow | `app/workflows/` | Compose typed steps, checkpointing and failure decisions |
| Integration | `app/integrations/` | Inject a supported capability-specific external port |
| Contract | `app/contracts/` | Validate shared inputs, outputs and persisted state |

Register stable IDs/versions, typed schemas, permissions, timeouts, retry
eligibility, source/docs and consuming workflows in the offline catalog. Keep
runtime registration explicit; a documentation entry does not grant a tool.
No arbitrary expressions, user Python, dynamic import paths or shell commands
are evaluated from requests or config. Mutations are not silently retried.

Run the generated test, strict typing and `make verify`. Add meaningful denied,
malformed, deadline and cleanup cases. Update the local README and regenerate
references with `uv run agentctl docs generate`. Test actual local protocol behavior
for integration changes. Use a coding skill from `.agents/skills/` for the
specific task; those procedures are distinct from runtime application skills.
