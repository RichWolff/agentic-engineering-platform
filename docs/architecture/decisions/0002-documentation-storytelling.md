# ADR 0002: Task-first documentation and Mermaid data-flow diagrams

> Historical decision: this records the earlier repository design. Current
> scaffold behavior is described in [ADR 0003](0003-fastapi-scaffold.md),
> [the ontology](../ontology.md), and [engineering policy](../../governance/constitution.md).

- Status: Accepted
- Date: 2026-11-28

## Context

The platform governs workflows that cross people, repositories, checks, and
release artifacts. Prose alone makes these boundaries difficult to scan, while
large diagrams become hard to review and keep current.

## Decision

Documentation starts with the reader's goal and outcome, then explains the
important path and evidence. Use small Mermaid data-flow diagrams for changes
that move data or control across component, trust, persistence, workflow, or
release boundaries. Label arrows with the data or event. State clearly which
steps are implemented and which remain manual or planned. Apply the same rules
to the platform and all projects using its `docs` profile.

## Consequences

Mermaid source stays next to the feature and renders in GitHub Markdown and
Sphinx. CI builds Sphinx strictly. Consumers receive a practical doc standard
and example; the platform's manifest records the requirement even though
automated profile enforcement is not yet available.
