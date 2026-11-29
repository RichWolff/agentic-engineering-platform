# Tool extension point

Future typed callables providing one capability to agents or workflows.

## Contents and boundaries

No tools execute yet. For example, read_document would own input/output, external I/O, permissions, and failure behavior. Tools must not import routes, workflows, or agents.

## Work here

Inject external clients and test success, invalid input, and failure paths under tests/tools without real credentials.

[Parent guide](../README.md) · [Shared instructions](../../AGENTS.md) · [Ontology](../../docs/architecture/ontology.md)
