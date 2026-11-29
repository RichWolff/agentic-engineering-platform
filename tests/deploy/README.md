# Verify deployment and CI behavior

These tests exercise optional local deployment and the supplied CI examples.
They do not enforce scaffold folder layout, README coverage, or site design.

- `test_local.py` injects a Docker command runner to verify ownership, lock,
  immutable image selection, migration ordering, safe errors, compatible
  rollback and preservation of persistent data.
- `test_preflight.py` uses real disposable SQLite files for fresh/prior migration,
  consistent backup, corrupt/divergent schema and sanitized helper CLI results.
- `test_ci.py` checks workflow execution/security semantics: immutable action
  references, stable existing check IDs, bounded jobs, least privilege, and
  explicitly enabled publication with SBOM/provenance.
- `test_image.py` builds an owned Docker image and runs a complete local digest
  deployment, injects an unhealthy image, and checks compatible rollback while
  retaining a persistent marker and backup. These tests are `container` marked
  and excluded from default tests.
- `conftest.py` creates unique owned image tags. `AGENT_TEST_IMAGE=sha256:...`
  explicitly reuses an already installed immutable test image for publication
  verification; only the fixture's newly created local tag is removed.

```bash
uv run pytest tests/deploy -m 'not container' --no-cov
uv run pytest tests/deploy -m container --no-cov
```

Container verification requires local Docker/Compose and creates only unique
fixture resources. Cleanup verifies UUID labels before deleting fixture-owned
volumes; the deployment helper itself preserves user data and images. Test
command output is retained on failures; no blanket Docker prune is used.

[Parent guide](../README.md) · [Deployment usage](../../deploy/README.md)
