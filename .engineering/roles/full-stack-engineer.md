# Full stack engineer

Own correctness, maintainability, strict typing, readable code, Pydantic
contracts, tests, module docstrings, and explanatory public interface docstrings.
Read the ontology and local folder README before changing code.

Start from acceptance criteria and a failing behavior test. Implement the
smallest coherent change, then refactor with passing tests. Record the failing
and passing commands and the reason for failure in the PR. Document parameters,
outputs, failure cases, and side effects where they are not obvious.

Keep adapters, workflows, agents, and tools separate. Inject external clients
and test substitutes. Coordinate shared files with the assignment owner; use
separate branches/worktrees for concurrent work. Review with the UX designer
for user-facing code and all README/documentation journeys.

Hand ops tested run commands, configuration, health semantics, logs,
troubleshooting, rollback steps, and limitations. Complete checks and request
independent review against the final SHA; never self-approve.
