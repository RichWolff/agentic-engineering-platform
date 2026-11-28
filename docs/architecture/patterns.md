# Patterns for governed engineering work

These patterns help teams apply the platform consistently. They are
deliberately small: each pattern addresses one recurring engineering problem
and leaves a clear piece of evidence.

## 1. Declare policy once

Store the project name, language, and selected profiles in
`.engineering/project.yaml`. Review profile changes like code. Avoid requiring
tools for a stack the project does not use.

**Use when:** the repository needs an explicit, reviewable engineering
baseline.

**Evidence:** the manifest is committed; CI runs the selected checks. Today,
the platform package records this policy but does not resolve profiles
automatically.

## 2. Validate at integration boundaries

Use Pydantic models when data crosses an API, agent tool, persisted file, or
other service boundary. Reject unknown fields, validate before business logic,
and keep the validated model as the contract used by tests and documentation.
Use Pydantic AI for LLM agents when those are introduced.

**Use when:** another component or person can send data that this project must
trust or interpret.

**Evidence:** contract tests cover valid input, missing fields, extra fields,
and incompatible changes.

## 3. Turn a change into reviewable evidence

Run independent CI jobs for code quality, tests, documentation, security, and
package builds. Aggregate the required jobs into one gate. Link the gate result
and reviewer decision to the same immutable commit SHA.

**Use when:** a change needs more than a local developer's claim that it works.

**Evidence:** check results, a reviewer approval, and a release record all
identify the candidate SHA. Mark checks that did not run as `not_run`; do not
infer success from another check.

## 4. Make missing automation explicit

If a control is required but tooling does not exist yet, record a bootstrap
exception with an owner, manual steps, risks, compensating controls, target
release, and expiration condition. Keep using the manual procedure until the
capability is delivered and adopted.

**Use when:** a team must proceed before its governance automation is ready.

**Evidence:** a validated exception record and a dated closure when the
automation becomes available.

## 5. Tell the data-flow story

Pair a short task-first explanation with a Mermaid data-flow diagram whenever a
feature crosses a component, trust, persistence, workflow, or release boundary.
Label arrows with the data or event. Keep one diagram on one flow and explain
what is implemented versus planned.

**Use when:** a reader needs to understand where input comes from, how it
changes, or where the result goes.

**Evidence:** a strict Sphinx build and a reviewed diagram that matches the
implementation.

For the project-level checklist and copyable manifest, see
[Use the platform in a project](../getting-started/using-the-platform.md).
