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

## Follow-up: actual handoffs and developer examples

Against root workflow/contracts commit 8713095, catalog crawl and verification
now use the actual CrawlInput/CrawlResult and
EvidenceVerificationInput/VerifiedEvidence schemas. ReportInput documents the
three actual checkpoint bindings; the objective and run identity are captured
by the private report closure. No standalone report callable is invented.

Actual RED: `uv run pytest tests/generation/test_catalog.py -q -k each_capability`
failed with missing examples/artifact.save.request.json before example generation
was implemented. GREEN: all four catalog tests pass, including JSON-Schema
validation of each capability's deterministic request and response fixture.
The generated page now explains concrete source, consumers, context and failures,
with expandable readable examples and downloadable JSON. Fixture generation
executes native pure skills only; no live run, artifact write or remote I/O occurs.

Actual additional RED: `uv run pytest tests/generation/test_components.py -q -k
generated_docs` failed with toc.not_included and myst.xref_missing warnings. The
generated guide was not yet adopted in navigation and linked an excluded README.
Fixed the guide with explicit orphan metadata and a link to the actual docs index.
The same actual strict Sphinx test then passed before any navigation adoption.

Author Chromium inspection at 1440px and 390px used the actual PyData theme and
repository diagram/guides CSS. The first rendered evidence subgraph made labels
small; changed only its internal layout to top-to-bottom. Reviewed final desktop
and both narrow horizontal-scroll extremes: labels fit their SVG, page width
equals viewport width, and no Mermaid syntax errors occur. Capability example
dropdowns open and code blocks scroll within a 390px page. Screenshots under
/tmp/r6-browser-artifacts are untracked inspection artifacts, not independent
approval. Root must inspect its final integrated navigation/pages separately.

Final follow-up GREEN: the full tests/generation suite passed 22 tests in 52.87s
with 97.12% combined line/branch coverage of app/generators and app/catalog.
Strict mypy passed for all seven source/test modules in this scope. Generated
guides and the expanded reference pages passed actual warning-as-error Sphinx
builds; their JSON schema/example downloads were copied successfully.
The generated component guide's separate input/behavior/output Mermaid was also
rendered and visually inspected at 1440px and 390px, including the narrow scroll
extremes. Its labels remain readable and the browser page has no horizontal
overflow outside the intended diagram/code containers. All pre-commit hooks pass.
