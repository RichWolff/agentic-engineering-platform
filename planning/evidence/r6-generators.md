# R6 generators and offline references

Owner: full stack implementation agent, isolated feature/template-generators
worktree at baseline 6c60459. Scope: new app/generators, app/catalog,
tests/generation, local guides and this evidence. Shared CLI, source initializer,
packaging configuration and Sphinx hooks remain root integration responsibilities.

## Actual TDD ledger

1. RED: `uv run pytest tests/generation/test_components.py -q` exited 2 with
   ModuleNotFoundError for app.generators before implementation.
2. Implemented typed module/test/docs generation, complete conflict preflight,
   safe names, symlink refusal, and cleanup of partially created files.
3. First generated-project run exposed a real workflow helper mismatch:
   validate_steps requires explicit limits. Fixed the generated call.
4. RED: `uv run pytest tests/generation/test_catalog.py -q` exited 2 with
   ModuleNotFoundError for app.catalog before implementation.
5. Added deterministic built-in registry/schema/flow output. Twenty behavior and
   failure tests passed at 96.55% combined line/branch coverage before expanding
   generated-code quality acceptance.
6. Actual generated Python checks exposed module imports after definitions and
   formatting differences (22 Ruff E402 errors and 10 files needing Black).
   Refactored to bundled, reviewed, formatted editable examples. Generation
   requires no runtime formatter or template-engine dependency. Actual generated
   source/tests passed Black, Ruff and strict mypy in five independent projects.
7. Strengthened SDK tests to assert the actual selected tool's returned value,
   in addition to usage counters and typed final output. Final result-tool
   acknowledgements are excluded by exact selected tool name. SDK TestModel
   provides wiring evidence, never live-model accuracy evidence.

Coverage subprocesses remove pytest-cov auto-start environment variables so
temporary copies of the app are not miscounted as unexecuted maintained source.
Their actual behavior/type/format commands still execute normally.

## Public interfaces

- `app.generators.generate_component(root, kind, name) -> list[Path]`: explicit
  tool/skill/workflow/agent/integration choice; typed working normalization example,
  actual behavior tests and task-first docs; refuses overwrite before writes.
- `generate_mcp_config(root, name, profile="synthetic") -> list[Path]`: disabled
  config data, fixed profile only; no command/argv/configured executable execution.
- `app.catalog.build_catalog() -> CapabilityRegistry`: versioned explicit built-ins
  with schemas, effects, permissions, timeout and guide references. No live discovery.
- `generate_reference(output) -> list[Path]`: capabilities.md, capabilities.json,
  research-flow.md, schemas/{capability-id}.input.json and .output.json. Disposable
  derived output is regenerated deterministically; component source is never replaced.

The catalog distinguishes actual registered research.collect from native calls
and logical workflow-phase metadata. It never registers all entries as SDK tools
or grants approval. Synthetic adapter entries describe capability-specific ports,
not a universal execute operation. No real business/data/event connector exists.

## Verification and integration limits

Final API-slice GREEN: `uv run pytest tests/generation -q --cov=app/generators
--cov=app/catalog --cov-report=term-missing --cov-fail-under=90` passed 20 tests
with 96.53% combined line/branch coverage. Generated files also ran their real
behavior tests, pinned Black, Ruff and strict mypy in independent projects.
`uv run mypy app/generators app/catalog tests/generation` passed.

An actual wheel build included all ten module/test template resources. A minimal
strict Sphinx build generated capability pages, flow and every downloadable JSON
schema with no warnings. Root owns final CLI, API/OpenAPI and docs integration,
package rationale, actual source-template bootstrap and integrated verification.
Independent review and final integrated browser inspection remain required;
no independent approval, deployment or publication is claimed here.

Rollback: remove the new generator/catalog modules and root composition links.
Generated component rollback removes only the listed returned files and any
explicit registration the downstream developer later adds. No source initializer,
existing project file, live connector, credential or persisted user data changes.
