# Ontology: agents, tools, and workflows

Use these terms in code, assignments, READMEs, and reviews. Start here before
adding a component so users and development agents share the same model.

| Term | Meaning | Owns / interacts with |
| --- | --- | --- |
| Development agent | A coding assistant working under an assigned repository role | Edits code/docs, follows instructions, supplies review evidence |
| Application agent | A runtime LLM component performing one bounded task | Accepts validated input/context, uses explicitly supplied tools, returns validated output |
| Tool | A typed callable providing one capability | Inputs, outputs, errors, side effects, and injected external clients |
| Application workflow | Explicit orchestration toward an outcome | Sequences agents/tools; owns completion, failure, timeout, and retry decisions |
| Contract | A Pydantic model defining exchanged data | Validation across HTTP, agent, tool, and workflow boundaries |
| GitHub Actions workflow | Repository automation | Runs CI or publishing; it is not application orchestration |

Development agents are configured through repository instructions and role
briefs. They do not live in `app/agents`. Those packages are reserved for the
application a team builds from this scaffold. Instructions are not a sandbox.

## Supporting development entities

These terms describe responsibilities and records a coding agent may work with.
They do not imply new runtime services or a directory for every noun.

| Entity | Meaning | Scaffold example or boundary |
| --- | --- | --- |
| Role | Responsibility and expertise assigned to an agent | UX designer and full stack engineer briefs |
| Task / assignment | Scoped work with an owner, baseline, allowed paths, and acceptance criteria | Assignment record and PR |
| Instructions / policy | Rules guiding development | Root/scoped AGENTS.md and engineering policy |
| Skill | Reusable procedure an agent follows | A documentation usability review procedure; no shared skill runtime is installed |
| Context / resource | Information used to understand a task | Folder README, code, contracts, and architecture records |
| Session / run | One execution of an agent working toward an outcome | A development session or future application agent invocation |
| State | Current progress and intermediate execution results | Failing test, implementation complete, review pending |
| Memory | Selected information retained across sessions | Explicit project decisions; private session history stays local |
| Artifact | A concrete output of work | Commit diff, test report, screenshot, README |
| Handoff | Transfer of responsibility with relevant context | Candidate SHA, contracts, checks, limitations, and ops instructions |
| Environment / workspace | Where code runs and which dependencies/permissions are available | Isolated worktree and Python 3.14 environment |
| Permissions / approvals | Allowed actions and separately recorded authorization | Runner tool permissions and independent human merge approval |
| Evaluation / check | Evidence assessing an outcome | pytest, typing checks, or an evidence-backed UX review |
| Hook / event | Lifecycle trigger and configured response | Git pre-commit checks; runner-specific hooks need explicit configuration |
| Model / provider | Reasoning engine and its supplying service | Coding-assistant configuration; application models are deferred |

A role defines responsibility; a development agent carries out an assignment
under that role. Instructions govern the work, a skill guides a recurring
procedure, tools perform operations, and a workflow coordinates steps. Context
informs decisions. State belongs to a current run; memory carries selected
information across runs. Artifacts contain outputs, evaluations assess them,
and approvals authorize the next action. Evidence from an author or validator
does not substitute for independent approval.

Use handoffs to preserve the goal, interfaces, final SHA, executed checks,
unresolved risks, and next owner. An ops handoff must include tested run/stop,
configuration, health, logging, troubleshooting, and rollback guidance. Do not
store secrets or private session transcripts in versioned memory/artifacts.

## Allowed interactions

HTTP routes validate input and translate results. A simple health route can
return a contract directly; meaningful orchestration belongs in workflows.
Workflows call agents and/or tools. Application agents use Pydantic AI when
implemented and receive an explicit set of tools and dependencies. Tools
implement capabilities without importing routes, workflows, or agents.
Contracts import no application orchestration or adapters.

```{mermaid}
:zoom:

flowchart TB
accTitle: Future extension path through explicit application boundaries
accDescr: HTTP adapters pass validated requests to workflows. Workflows coordinate agents and tools, using shared contracts. The orchestration and capability components are future extension points.
  subgraph http["HTTP boundary"]
    direction LR
    caller[Caller] -->|HTTP request| route[Route]
  end
  subgraph orchestration["Future orchestration"]
    direction LR
    workflow[Workflow] -->|bounded task| agent[Application agent]
  end
  subgraph capability["Future capabilities"]
    direction LR
    tool[Tool] -->|validated request| external[External service]
  end
  http -->|typed input and output| orchestration
  orchestration -->|explicit tool call and result| capability
```

The diagram describes the permitted extension architecture. Today only the
HTTP health endpoint and its Pydantic contract execute. No model, external
service, application agent, tool, or application workflow is implemented.
Keep clients injected at composition points, not created through import-time
network calls or implicit global registries. A workflow calls independent
agents sequentially by default; introduce concurrency only with a stated
isolation, cancellation, and failure policy.

## Add another capability

1. Read the relevant folder README and define acceptance criteria.
2. Add shared input/output models to `app/contracts` only when data crosses a boundary.
3. Write failing behavior tests in the corresponding test folder.
4. Put the capability in its named module under agents, tools, or workflows.
   For example, a future `summarize` agent can use a `read_document` tool in a
   `review_document` workflow. A second agent gets its own module and tests;
   do not combine unrelated responsibilities in one large agent prompt.
5. Inject tools/clients into the agent or workflow. Define timeouts, errors,
   retries, permissions, and side effects before exposing a route.
6. Update folder guides and the data flow; test with substitutes and request
   independent review. Default tests must not require paid model calls.
