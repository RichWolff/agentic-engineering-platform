# ADR 0003: Convert the library into a Python 3.14 FastAPI scaffold

- Status: Proposed; independent human review pending
- Supersedes the library distribution portions of ADR 0001

The project is a GitHub template for agent-assisted development. The implemented
starter is a typed liveness API with documented extension boundaries, not an
installable governance library. Runtime agents use Pydantic AI when introduced.

Canonical folder READMEs explain every maintained directory and are included
in Sphinx. Role briefs distinguish development agents from application agents.
Python 3.14, strict checks, TDD evidence, and independent human governance review
are mandatory. See the ontology and migration guide for interfaces, boundaries,
and rollback. Existing v0.0.1 consumers can retain that historical package tag.
