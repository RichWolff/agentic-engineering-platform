# Patterns for extending the scaffold

Start with [the ontology](ontology.md) and the [published folder guides](../folder-guides/index).

- **Adapters stay thin.** Routes translate HTTP into typed application inputs.
- **Contracts define boundaries.** Put shared Pydantic input/output records in
  contracts; reject invalid data before side effects.
- **Workflows own orchestration.** Give each workflow a clear completion rule
  and explicit timeout/failure handling; add agents only when reasoning is needed.
- **Tools declare effects.** Name the capability, expose typed interfaces,
  inject clients, and explain permissions and errors.
- **Tests precede behavior.** Show the failing test, implement, then refactor.
  Substitute external services and models in default tests.
- **Guidance travels with code.** Update the local README and related module
  docstrings in the same change; published folder guides include those READMEs.
- **Humans review evidence.** Record exact SHAs, checks, and limitations;
  never substitute candidate validators for independent policy approval.
