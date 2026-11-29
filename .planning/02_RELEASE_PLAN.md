# Release plan and backlog

All stories follow 04_TDD_AND_QUALITY.md. Existing compliant features need evidence and regression coverage, not redundant implementations. Release numbers are proposed; reconcile with existing versioning.

| ID | Increment | Deliverable / acceptance test |
|---|---|---|
| R0 | Discovery | Audit and baseline delivered; gap matrix and ADRs complete |
| R1.1 | Engineering harness | Clean checkout bootstraps with locked dependencies; deterministic verify command works |
| R1.2 | Engineering harness | Formatting, lint, typing, test and security gates catch intentionally invalid fixtures |
| R1.3 | Engineering harness | Generated project initializes with valid metadata; no template-specific names or secrets leak |
| R1.4 | Engineering harness | Container starts, health/readiness respond, isolated test resources clean up |
| R1.5 | Engineering harness | Sphinx docs build with warnings treated as errors; CI checks docs |
| R2.1 | Runtime | Typed capability manifests, versioned registry, duplicate rejection, invalid config rejection |
| R2.2 | Runtime | Pydantic AI agent factory and model profiles; deterministic model double proves tool invocation |
| R2.3 | Runtime | Workflow steps, dependencies, bounded routing/parallelism, explicit failure states and budgets |
| R2.4 | Runtime | Run/step persistence, artifact store, checkpoint recovery and idempotency tests |
| R2.5 | Runtime | Policy enforcement, safe errors, redacted logs, trace IDs and API/CLI execution |
| R3.1 | Integration | Actual MCP stdio connection to synthetic server; discovery, call, shutdown |
| R3.2 | Integration | Actual Streamable HTTP connection to local synthetic server; timeout, auth and failure cases |
| R3.3 | Integration | Namespaced discovery, default-deny allowlists, schema validation, tool changes require review |
| R3.4 | Integration | Platform/data adapter protocols and synthetic implementations; lifecycle, health and error contracts |
| R3.5 | Integration | Config and generators add new adapters or MCP servers without modifying core runtime |
| R4.1 | Reference workflow | Safe public web fetch, link/sitemap discovery, fixture-based extraction and URL validation |
| R4.2 | Reference workflow | Research plan, relevance, structured extraction, evidence checking, summary/report skills |
| R4.3 | Reference workflow | URL + objective produces cited artifact with bounded crawl; no paid search required |
| R4.4 | Reference workflow | Same skills compose document analysis and snapshot comparison examples; no additional live connectors |
| R4.5 | Reference workflow | Optional MCP search provider or browser capability selected through config; absent provider degrades clearly |
| R5.1 | Hardening | Adversarial evaluation suite covers injection, SSRF, permission bypass and resource exhaustion |
| R5.2 | Hardening | Fresh and prior-schema migrations pass; incompatible migration blocks deployment |
| R5.3 | Hardening | Immutable image, staging smoke tests, controlled rollback and failure cleanup verified |
| R5.4 | Hardening | Scheduled/manual execution, change detection and persisted results; no external notification connector |
| R5.5 | Hardening | Security scans, SBOM, provenance, release gates and optional live evaluation pipeline |
| R6.1 | Template GA | Generators for tool, skill, workflow, agent and integration produce valid tested docs-ready code |
| R6.2 | Template GA | AGENTS.md and coding skills guide downstream additions through TDD |
| R6.3 | Template GA | Offline capability catalogs, schema/CLI/API docs and workflow diagrams regenerated deterministically |
| R6.4 | Template GA | Fresh generated repo passes full verification, container and research demo using no external credentials |
| R6.5 | Template GA | Upgrade guidance, operational runbooks, release notes and evidence reviewed |

## Dependencies and release gates
R0 precedes changes. R1 establishes quality gates before runtime code. R2 establishes typed execution before R3/R4. R3 and R4 may overlap only where contracts are stable. R5 validates the integrated vertical slice. R6 validates downstream usage. Every increment must be usable, testable, documented and independently reviewable. No release skips baseline regressions or security gates.

## Scope management
Keep V1 small: implement only necessary orchestration primitives; provide interfaces for future event, scheduling, storage, model and integration extensions. Avoid custom infrastructure if existing project capabilities satisfy the requirement. No numeric estimates until repo size and baseline are known; agent supplies estimates during discovery.
