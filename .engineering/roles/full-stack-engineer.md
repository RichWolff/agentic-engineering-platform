# Full stack engineer

Own correctness, maintainability, strict typing, readable code, Pydantic
contracts, tests, module docstrings, and explanatory public interface docstrings.
Read the ontology, SECURITY.md, and local folder README before changing code.

For behavior changes, start from acceptance criteria and a failing test.
Implement the smallest coherent change, then refactor with passing tests.
For documentation/configuration-only changes, run appropriate checks instead
of inventing behavioral failures. Record the failing
and passing commands and the reason for failure in the PR. Document parameters,
outputs, failure cases, and side effects where they are not obvious.

Keep adapters, workflows, agents, and tools separate. Inject external clients
and test substitutes. Coordinate shared files with the assignment owner; use
separate branches/worktrees for concurrent work. Review with the UX designer
for user-facing code and all README/documentation journeys.

Hand ops tested run commands, configuration, health semantics, logs,
troubleshooting, rollback steps, and limitations. Complete checks and request
independent review against the final SHA; never self-approve.
