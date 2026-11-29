# Mandatory test-driven development

## Red → green → refactor
For each new behavior, including scaffolding, first write a test expressing the externally observable requirement. Run it and capture the expected failure caused by missing behavior (not unrelated environment failure). Implement the smallest change that makes it pass. Run focused and related regression tests. Refactor while keeping tests green. Record test name, command, expected red reason, actual red output/exit code, green output and refactor result in the story evidence. Prefer separate red/green commits locally where repository policy allows; never merge a failing commit to protected main. For existing features, write characterization tests before modifying them. Passing characterization tests are not fabricated red evidence; add a failing test for the new requirement.

## Scaffold and infrastructure TDD examples
| Behavior | First test |
|---|---|
| New package layout | Generate into temporary directory; import installed package from outside source tree |
| Tool generator | Generated tool registers, validates input, rejects bad input, has docs and tests |
| MCP client | Discover synthetic server tool; reject denied call; verify shutdown |
| Config loader | Reject unknown keys, missing secrets and invalid graph references |
| CI workflow | Validate YAML/actionlint and expected triggers, required checks, permission and cleanup policies |
| Docker scaffold | Build image; start disposable container; health/readiness and non-root process tests |
| Migrations | Upgrade clean/prior DB, verify data and schema; reject divergent migration heads |
| Docs generator | Fixture registry yields correct documented fields and no secret values; deterministic output |
| Deployment script | Fake command runner verifies ordered actions, failure handling, no unsafe prune |
| Template init | Generate temporary repo, bootstrap, test, docs, build; validate project name substitution |

Use temporary files/directories and synthetic credentials. Infrastructure tests should initially fail for missing observable behavior; syntax-only tests do not establish operational correctness. Add real disposable integration verification after unit tests.

## Test layers
Unit (pure functions), contract (Pydantic/JSON Schema and adapters), integration (local DB, MCP transports, HTTP fixtures), workflow (state, dependencies, branching, bounded concurrency, retry, recovery), e2e (CLI/API -> artifact), security (injection, SSRF, unauthorized discovery/execution, secret leakage, unsafe path traversal), migration, deployment, docs, template generation. Use pytest, Hypothesis where useful, Testcontainers or equivalent disposable services. Existing tests remain authoritative unless a behavior change is explicitly justified.

## Agent evaluations
Use Pydantic AI test models/doubles for deterministic tool-selection and structured-output tests. Keep live inference optional and separately gated. Version datasets, prompt/model profiles, expected outcomes, rubric and evaluator code. Include positive, negative, missing data, conflicting sources, malicious content, and failure/recovery cases. Measure task completion, schema validity, tool arguments, claim support, citation correctness, completeness, policy violations, latency and token usage. Deterministic acceptance: 100% required contract/policy tests pass, zero unauthorized calls, all factual claims in controlled fixture output have supporting fixture evidence. Define live-model thresholds during discovery based on a baseline; never imply mock model tests measure live model accuracy.

## Quality gates
Required checks: format, lint, type checks, unit/contract/integration, deterministic evals, security, docs, container startup, migrations where applicable, generated project smoke. Set coverage baseline from discovered repo; proposed new/changed runtime code >=90% line coverage with branch coverage for policy paths. Coverage is supplementary; negative cases are required. No blanket skips, suppressed errors or weakened assertions. Document justified exceptions and expiration. Verify with one documented command.
