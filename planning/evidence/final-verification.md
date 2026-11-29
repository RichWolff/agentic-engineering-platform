# Integrated local candidate verification

Candidate worktree: `/tmp/agent-application-v1`, branch
`feature/agent-application-v1`. Committed foundation head: f780bf7; remaining
completed source/guides were staged for protected human review. The user has now
approved those changes and AGENTS.md explicitly; see protected-approval.md. Local
commit and workspace integration are authorized. The exact resulting SHA is
recorded in workspace-integration.md: e91d91572f537e7ae81cd2d4024e64bf8261a2df. No remote push, release,
publication or target settings change is authorized by this local action.

## Actual final results

| Check | Result / evidence |
| --- | --- |
| Full deterministic pytest with app coverage | 379 passed, 6 explicit container/PostgreSQL deselected;79.55s; `/tmp/agent-final-coverage.json` |
| Coverage | 94.63% statements;92.67% combined line/branch;84.73% branch-only; existing80% gate unchanged |
| Actual PostgreSQL | 3 passed,382 deselected;14.85s; fresh/N-1 migration and schedule persistence using owned disposable containers |
| Runtime controls | 11/11;6 claims;citation precision1.0;15 TestModel requests;8 actual tool calls; `/tmp/agent-final-evaluations.json` |
| Strict typing/lint/format | mypy141sources; Ruff/Black pass |
| Required local hooks | All pre-commit hooks pass including secret/file hygiene; `/tmp/agent-final-hooks.log` |
| Strict docs | Sphinx warnings-as-errors passes, complete offline catalog/schema/OpenAPI/CLI/flow generation; `/tmp/agent-integrated-docs.log` |
| Browser | Chromium1440px/390px:24page visits,12graph renders; no syntax/clipped labels/page overflow/header wrapping; `/tmp/agent-application-browser/results.json`; screenshots actually inspected |
| Real HTTP startup | Process liveness, root redirect and interactive docs passed on owned ephemeral loopback process; stopped in finally |
| Package | sdist and wheel built; installed imports tested outside source |
| Security | pip-audit no known vulnerabilities; Bandit/actionlint pass; Trivy0 selected findings; `/tmp/agent-final-trivy.log` |
| SBOM | Actual CycloneDX dependency SBOM `/tmp/agent-final-dependency-sbom.json` |
| Fresh downstream | `/tmp/agent-final-generated-project`: locked bootstrap, full make verify, package build and cited fixture demo passed; `/tmp/agent-generated-final.log` |
| Fresh downstream Docker | 3 real tests passed,382 deselected;92.11s; non-root readiness, owned digest deploy/failure/backup/compatible rollback and safe cleanup |
| Remote CI / publishing / live model quality | Not run; no configured authorized production target; no claims from local doubles |

The first final test shell was externally terminated with exit143 before
completion; it was not counted. The complete rerun above passed. No unresolved
behavioral test failure is hidden. Optional provider quality/authentication and
production performance are not measured by these fixture controls.

The generated-project smoke used a newly initialized source copy, not the current
checkout renamed in place. It retained the owned checkout for diagnosis and
removed only its temporary demo state. Docker tests preserved their state/backups
through rollback and stopped/remediated only UUID-owned resources. No blanket
Docker prune or unrelated service changes occurred.

## Independent review

Architecture, framework and security agents delivered separate scoped source,
protocol, operational and documentation reviews. Original RED findings covered
SQLite checkout/symlink paths, unfinished run success, JSON Schema semantics,
remote regex ReDoS, discovery teardown, configuration/default storage, state-only
ops, ambient test/fixture isolation, MCP endpoint snapshots and PostgreSQL owner
length. Authors supplied regression fixes; reviewers retested original probes.
See `a24-architecture-qa.md`, `r5-platform.md`, `r5-runtime-evaluations.md` and
`r6-generators.md`. Authors/subagents did not grant independent human approval.

## Human review packet

Automatic approval review rejected (1) an optional CI setting change and
(2) committing staged governance files because independent human review is
required. The optional rejected CI edit was not applied; no alternate execution
or indirect workaround was attempted.

Existing root AGENTS.md:71–73 says:

> Changes to mandatory policy, .engineering/, CI, security, ownership, and approval
> controls require independent human review.

The exact protected candidate diff is `/tmp/agent-protected-review.patch`,
SHA256 `56bb2df255993a68c238ac2271f945da538fb0495b829dead0f17c72c2fc13ee`.
It contains immutable action pins, bounded CI jobs/security scans, optional manual
image publication (off by default), updated scaffold policy/roles/security and
focused coding procedures. It does not execute publishing or configure remote
permissions. The user explicitly approved this exact protected diff and AGENTS.md changes in
the next turn. Its hash was verified unchanged before proceeding. That approval
unblocks local commit/integration; it does not establish a public release.
