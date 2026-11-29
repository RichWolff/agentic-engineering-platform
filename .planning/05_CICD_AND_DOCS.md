# Engineering, CI/CD, deployment and documentation

## CI/CD
Reuse existing shared engineering harness and versioned reusable workflows if present. Use uv locked installs (or documented existing equivalent), Ruff formatter/lint, mypy, pytest, coverage, pre-commit, pip-audit, Bandit, Gitleaks, Trivy, actionlint as compatible. Minimize permissions; pin third-party actions to reviewed immutable SHAs; avoid privileged fork PR jobs and untrusted interpolation; use environment secrets/OIDC where supported. Build SBOM and provenance. Use concurrency controls and timeouts. Avoid duplicating builds and checks.

| Trigger | Required outcome |
|---|---|
| Local | Bootstrap, format/lint/type/test/docs via standard commands |
| PR | Required quality, contract/integration, deterministic eval, security, docs and disposable build/startup checks |
| Main | Publish immutable verified image to configured GHCR, deploy staging when enabled |
| Release | Promote same tested image digest to configured production with environment approval |
| Nightly/manual | Extended tests, optional live eval, security scan, owned-resource reconciliation |
| PR close/failure | Collect diagnostics, remove owned temporary resources |

Provide GitHub bootstrap guidance for template flag, rulesets/branch protection, required check names, environment protections, permissions and secrets. GitHub template copying does not transfer all repository settings or future updates. Do not change settings without authorization. Test fresh generated project in CI with no external credentials. Keep required check names stable. Provide opt-in deployment configuration: absent target must explicitly report skipped/not configured, not falsely pass a deployment.

## Deployment
Initial target Docker Compose unless existing target is better justified. Build non-root image with health and readiness endpoints and locked deps. Deploy by digest, acquire lock, validate config, record prior digest, back up state where needed, run migration preflight, migrate, start, verify readiness and smoke tests, record result. Roll back application only when schema compatible; otherwise explicit recovery procedure with operator approval. Test clean install, N-1 upgrade and controlled failures. Never use blanket docker prune on shared hosts; label disposable resources with owner/run ID, clean in finally/always, retain diagnostics before cleanup, reconcile abandoned owned resources, preserve persistent volumes and rollback images. Do not auto-delete user data. Document backup/restore and retention. No live deployment without configured target and permission.

## Documentation generation
Use Sphinx with MyST, autodoc/type hints, warnings-as-errors, Read the Docs config and PR previews when service configured. Generate offline from source/manifests and synthetic fixtures, never live MCP or external APIs. Generate tool, skill, agent, workflow, integration and MCP catalogs; Pydantic JSON Schemas; FastAPI OpenAPI; CLI help; dependency references; workflow graphs. Each tool page includes ID/version, purpose, typed input/output, example, permissions/side effects, timeout/retry, error types, source and consuming workflows; tests validate examples. Generate deterministic files into docs/generated with stale-output check if committed, otherwise build them in CI. Redact secrets and sensitive endpoint config. Build API docs and link validation (offline internal links required, external link checks optional). Maintain getting-started, architecture/ADRs, extension guides, MCP setup, security, deployment, migrations, recovery and runbooks. Document known limitations.

## Common commands and coding skills
Provide equivalent make/CLI commands: bootstrap, dev, lint, typecheck, test, test-integration, test-e2e, eval, security, docs, verify, build, migrate, smoke, clean. Provide agentctl commands: doctor, list tools/skills/workflows, scaffold tool/skill/workflow/agent/integration, MCP discover/validate/test, workflow validate/run, runs inspect, docs generate. Test command help and exit codes. Document offline vs live requirements. Add AGENTS.md and development SKILL.md files for component creation, MCP connection, integration contracts, migration, evaluation, docs, release, security and rollback. Each directs agents to write failing tests first, use generators, document and run verify.

## Distribution
Start in existing template repo. Preserve compatible existing shared standards. Record runtime package and shared CI extraction as later ADR if multiple projects justify centralization. Template version and upgrade notes must explain manual/automated downstream update strategy; no automatic inheritance claims.
