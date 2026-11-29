# ADR 0003: Use upstream agents and a fixed bounded research flow

Status: implementation direction from the approved plan; independent review pending.

## Context

R0 verified a working FastAPI scaffold and the gaps in planning/gap-matrix.md.
The plan requires a working research slice while preserving compatible assets.

## Decision

Use Pydantic AI Agent/tools/TestModel/usage limits and a small versioned manifest registry. The research flow has explicit prerequisites, budgets, cancellation and idempotent steps. No arbitrary expressions or user code in configuration.

## Alternatives and limits

A general workflow engine, visual editor or swarm is outside V1. Current handoff evals remain developer examples; application evals are separate.

## Migration and rollback

Keep capability IDs/versions in run snapshots; reject invalid graphs before effects. Roll back application code only with compatible stored-state schema.
