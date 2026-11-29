# Ontology: components, execution and ownership

Use the same terms in code, docs, tasks and reviews. A new noun does not require
a new service or folder. Start with one bounded workflow and add complexity
when actual behavior needs it.

| Entity | Meaning | Implemented example |
| --- | --- | --- |
| Development agent | Coding assistant acting under an assigned role | Staff behavioral UX/UI designer or full stack engineer |
| Application agent | Model-driven component with validated output and supplied tools | `app/agents/research.py` uses Pydantic AI |
| Tool | One typed callable with permissions, limits and side effects | Registered `research.collect`; native public retrieval |
| Runtime skill | Reusable bounded procedure, native or agent-assisted | Plan, analyze documents, verify exact quotes, compare snapshots |
| Coding skill | Instructions for recurring development work | `.agents/skills/extend-agent-component/SKILL.md` |
| Workflow | Explicit application orchestration owning success/failure decisions | `website.research` with five checkpointed steps |
| Step | One versioned capability invocation plus typed dependency bindings | Fetch receives the plan's validated request |
| Capability manifest | Stable ID/version, schemas, permissions, side effects and docs | `CapabilityManifest` in the offline registry |
| Registry | Explicit lookup/version selection; tools also validate SDK schema/permissions | `CapabilityRegistry`, `ToolRegistry` |
| Integration | Injected external I/O boundary with supported capability protocols | Actual MCP client; synthetic platform/data adapters |
| Contract | Pydantic boundary/persisted record rejecting unknown fields | ResearchRequest, ResearchReport, RunSnapshot |
| Model / provider / profile | Selected reasoning model, supplying endpoint and named configuration | ModelSettings and ModelProfiles, explicit use only |
| Policy | Runtime checks for permitted tools, safe network access and budgets | Granted permissions, approved MCP hashes, WebPolicy |
| Run | One immutable request/config snapshot and execution lifecycle | queued → running → succeeded/failed/cancelled |
| Checkpoint / state | Durable intermediate step output and progress | External SQLite/PostgreSQL run and step tables |
| History | Sanitized completed-run metadata, distinct from state | Optional external JSON history with retention |
| Memory | Curated cross-session knowledge or conversation context | User chooses location/recall policy; no automatic recall adapter |
| Artifact | Opaque saved output referenced by ID | External normalized snapshots and cited report JSON |
| Evaluation | Measured behavior or declared handoff criteria | Deterministic runtime cases; separate handoff rubric |
| Schedule | Explicit periodic bucket selection, not a daemon | `schedule.tick`, disabled until operator enables it |
| GitHub Actions workflow | Repository automation, distinct from application workflow | Quality, tests, security, docs and opt-in image jobs |

## How the runtime entities interact

```mermaid
flowchart TB
  subgraph composition[Composition]
    A[Validated config] -->|profile and approvals| B[Explicit capabilities]
  end
  subgraph execution[Execution]
    direction TB
    C[Workflow steps] -->|typed context| D[Bounded agent]
    D -->|permitted arguments| E[Registered tool]
  end
  subgraph persistence[Persistence]
    F[Run checkpoints] -->|UUID references| G[External artifacts]
  end
  composition -->|selected dependencies| execution
  execution -->|status and result| persistence
```

Routes and commands adapt input to the same service. Contracts import no
application orchestration. The runtime helper imports no research domain; the
composition root supplies closures and explicit bindings. Conditional routing
uses trusted Python predicates, never arbitrary expressions from config. Ready
steps may run in bounded parallel batches; mutations are not silently retried.
SDK-native tools and usage limits remain the agent framework's responsibility.
The application helper adds fixed step dependencies and durable checkpoints,
not a replacement general-purpose orchestration engine.

A model can request only the tools supplied by its AgentSpec and granted
permissions. MCP discovery returns untrusted metadata; only reviewed namespaced
IDs/schema hashes permit calls. Website text and search URLs remain untrusted
data. Instructions in a page cannot alter the tool registry or policy. These
checks constrain this application's supplied capabilities; repository
AGENTS.md instructions do not sandbox a coding assistant.

## Who owns what

Roles define responsibility; assignments define owner, allowed paths, baseline
and acceptance criteria. The staff behavioral UX/UI designer owns frontend and
documentation journeys, including folder/root READMEs and ops task completion.
Full stack engineers own maintainable typed code, TDD, explanatory docstrings,
contracts and operational correctness. A handoff includes the exact SHA,
executed checks, configuration, startup/stop, recovery, risks and next owner.

Code and nonsecret examples live in Git. Current state, history, artifacts and
curated memory live in explicit external user-owned locations. Filesystem access,
retention and backups are operator responsibilities. A passing test/evaluation
is evidence, not authorization or independent human approval. Derived projects
own their code and remote protection settings after copying the scaffold.
