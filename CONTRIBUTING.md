# Contributing

Read [AGENTS.md](AGENTS.md), the [root README](README.md), and the
[ontology](docs/architecture/ontology.md). Read the README and scoped instructions
in every affected folder. Use a feature branch, record ownership/scope, and
isolate concurrent work in worktrees. Coordinate shared configuration.

Write and run a failing behavior test, implement, then refactor. Record actual
red/green evidence in the PR. Run all commands in the
[developer guide](docs/getting-started/developing-the-platform.md). The UX designer
owns the README/docs/frontend journey; engineers own correctness, strict typing,
module/public interface docstrings, and ops details. Update folder READMEs in
the same change. Request independent review against the final SHA.

Use Conventional Commits with a scope, for example `feat(api): add health probe`.
Mandatory governance, CI, security, and ownership changes need independent human
review; passing candidate checks do not approve their own authority.
