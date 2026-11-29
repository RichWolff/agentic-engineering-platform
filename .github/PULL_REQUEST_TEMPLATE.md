## Outcome and scope

Describe the reader/user goal, behavior changed, and assigned paths.

## TDD and validation evidence

- Red: command, failing test, and why it failed before implementation.
- Green: command and result after implementation/refactoring.
- Checks: pre-commit, pytest/coverage, strict mypy, security, docs, server smoke.

## Documentation and handoff

- [ ] Root tree and affected folder READMEs match the code.
- [ ] Ontology and interface docs reflect changed boundaries.
- [ ] UX designer reviewed journeys (or explain why not applicable).
- [ ] Ops commands, configuration, health, troubleshooting, and rollback are current.
- [ ] Desktop/narrow browser evidence is attached for UI/diagram changes.

## Independent review

Name the final candidate SHA and reviewer. Authors cannot approve their changes;
CI is evidence of executed checks, not human approval or proof of TDD chronology.
