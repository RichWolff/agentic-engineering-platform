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
See [the ontology](ontology.md) for application agents and [governance](../governance/constitution.md)
for mandatory controls.
