# Development agents and review boundaries

Development agents receive a goal, baseline SHA, allowed paths, and acceptance
criteria. The assignment owner coordinates shared configuration; parallel
features use isolated branches and worktrees. The agent reads root and scoped
AGENTS.md files and local READMEs before editing.

The staff behavioral UX/UI designer owns frontend and documentation journeys,
including all folder READMEs. Full stack engineers own implementation, typed
contracts, TDD, explanatory docstrings, and accurate operational instructions.
Canonical briefs are in `.engineering/roles`; adapters are provided for Claude
Code and Copilot, while Codex reads AGENTS.md directly.

These are instructions and review responsibilities, not a filesystem sandbox,
agent scheduler, or automated ownership lease. Reviewers must compare changed
paths with the assignment and approve the exact candidate SHA. CI passing is
not human approval. Repository administrators must configure remote protections.
See [the ontology](ontology.md) for application agents and [governance](../governance/engineering-policy.md)
for mandatory controls.


## Procedures and evidence

Use the canonical skill in `.agents/skills` and assign a typed TaskSpec from
`.engineering/tasks`. Claude's skill adapter delegates to that same procedure;
Codex/Copilot instructions identify the canonical location. A skill never expands
allowed paths or tool authority. Follow the linked procedure; task/role/skill
references are documentation rather than a scaffold validation gate.

The offline evaluator assesses submitted declarations, not actual filesystem
changes or command execution. Reviewers compare the real diff and artifacts.
Future application runners can explicitly record sanitized outcomes in external
history, but no coding assistant or HTTP route is automatically instrumented.
See [the walkthrough](../foundations.md) and [human rubric](../reference/handoff-rubric.md).
