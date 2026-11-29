# ADR 0001: Bootstrap toolchain and consumer-zero governance

> Historical decision: this records the earlier repository design. Current
> scaffold behavior is described in [ADR 0003](0003-fastapi-scaffold.md),
> [the ontology](../ontology.md), and [engineering policy](../../governance/constitution.md).

- Status: Accepted for Release 0.0 bootstrap
- Date: 2026-11-28

## Context

The repository began without application code or engineering controls. The
platform must govern itself while its own engineering automation is still
being built.

## Decision

Start with `uv`, Pydantic, Ruff, Black, mypy, pytest, pre-commit, GitHub
Actions, Gitleaks, pip-audit, and Sphinx. Keep temporary manual governance
procedures in a version-controlled exception registry. Maintain a manifest
that applies relevant Python, library, Git, documentation, and security
profiles to this repository. Use Pydantic AI if and when platform agents are
introduced.

## Consequences

Local checks and CI can be defined immediately, but remote branch protection,
required review, and versioned documentation publication need an administrator
and configured remote. Feature leases, trusted previous-release governance,
automated lifecycle transitions, broad adversarial controls, and upgrade and
consumer validation remain future platform capabilities and are listed as
temporary bootstrap exceptions or release requirements.
