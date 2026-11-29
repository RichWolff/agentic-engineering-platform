# Deploy an owned local agent service

Use this optional helper to rehearse a deployment with a locally built immutable
image. It runs Docker Compose on the local Docker engine, binds the service to
loopback, and keeps state and backups in named volumes outside the checkout.
It does not configure a remote host, registry, credentials, or production target.

## Build and start

Requirements: Python 3.14, locked project dependencies, Docker with Compose, and
permission to use your local Docker socket. The Docker socket is administrative
access: use reviewed project images. Windows needs a Linux/WSL environment for
this helper's process lock.

```bash
uv sync --locked --all-groups
docker build -t agent-local:dev .
AGENT_IMAGE_ID="$(docker image inspect agent-local:dev --format '{{.Id}}')"
AGENT_DEPLOY_ROOT="$HOME/.local/state/example-agent-deploy"
uv run python -m deploy.local apply \
  --control-root "$AGENT_DEPLOY_ROOT" --project agent-example \
  --image "$AGENT_IMAGE_ID" --fixture
uv run python -m deploy.local status \
  --control-root "$AGENT_DEPLOY_ROOT" --project agent-example
```

`--fixture` explicitly selects bundled website/TestModel behavior when the
application service is configured. No provider key is required. Omit it when
adapting the service to your own explicitly configured provider. The helper
passes no host environment or credentials into the container. Host ports default
to an available loopback port; the printed `port` opens `/docs`, `/health` and
`/ready`. Set `--port` only when you need a stable local port.

## Deployment and recovery boundaries

1. Validate a local Docker endpoint, acquire a nonblocking process lock, and
   check the control UUID against every existing project container/state volume.
   A name collision never authorizes adoption or deletion.
2. Require an installed `sha256:` image identity. Images are never pulled by the
   deployment helper. Record the prior image and its expected database revision.
3. Inspect the packaged Alembic head and current SQLite revision without changing
   data. Unknown or divergent revisions stop before migration.
4. Back up an existing SQLite database consistently, run forward migrations,
   start the image, then check readiness and health.
5. On migration/startup failure, retain `failure.json` and the backup. Restore the previous
   application image only when its schema revision exactly matches current
   state. Otherwise stop the owned app and return `recovery_required`.

The current local target uses `/var/lib/agent/research/state.sqlite3` and
`/var/lib/agent-backups`, both owned by UID 10001. Containers use a read-only root,
dropped capabilities, no new privileges, a bounded private temporary filesystem,
and an explicit writable state volume. The local control directory contains
private UUID/config/current/failure records. Restrict access and retain it with
your volume backup: losing it deliberately prevents automatic adoption.

```bash
uv run python -m deploy.local rollback \
  --control-root "$AGENT_DEPLOY_ROOT" --project agent-example
uv run python -m deploy.local stop \
  --control-root "$AGENT_DEPLOY_ROOT" --project agent-example
```

`rollback` switches the application only after compatibility preflight. `stop`
removes only verified owned project containers/network. Both preserve database
and backup volumes, image identities, and control records. There is no automatic
migration downgrade, backup restore, volume deletion, image pruning or abandoned
resource adoption.

For `recovery_required`, keep the service stopped, save the control records and
named volumes, identify the failed image/schema and backup recorded in
`failure.json`, then have the data owner approve recovery. Rehearse restoration
into **new isolated storage** with a matching prior image before switching
service storage. Verify SQLite integrity, schema revision, readiness, a research
run and its artifacts. Retain original storage until the owner accepts the
recovery. This helper intentionally has no destructive restore command; adapt
and test that procedure for your deployment and data retention requirements.

Each apply retains a new UUID-named consistent SQLite backup when state exists.
The data owner must export backups off-host, encrypt/protect them as appropriate,
test restoration, and define retention. A backup in another volume on the same
host does not protect against host loss. The helper never removes backups or
retained prior images for you. PostgreSQL is supported by the application;
PostgreSQL deployment, backup and recovery need a separate configured procedure.

## Source and verification

- `local.py`: typed specs/records, safe command runner, ownership, process lock,
  local digest deployment, readiness and compatible application rollback.
- `preflight.py`: fixed owned-volume SQLite revision inspection, consistent
  backup and forward migrations. It reads packaged migrations from `app`.
- `trivy.yaml`: scanner cache/generated-output exclusions; no ignored findings.
- [Tests](../tests/deploy/README.md): deterministic command tests, actual SQLite,
  and explicitly selected owned Docker rollout/failure/rollback tests.

Run `uv run pytest tests/deploy -m 'not container' --no-cov`. Run real local Docker
verification explicitly with `uv run pytest tests/deploy -m container --no-cov`.
The test fixture records unique resource names and removes only its own volumes
and image tags after the production stop behavior has been checked.

## Optional publication

The `optional-image-publication` workflow is disabled until a repository owner
sets `ENABLE_IMAGE_PUBLISH=true`, configures the `image-publish` environment with
required reviewers/allowed main branch, and manually dispatches it on main.
Copying the template does not copy those remote protection settings.

The workflow verifies source, builds a uniquely tagged GHCR candidate with SBOM
and provenance, tests that exact manifest digest through the owned local image
and deployment tests, then promotes the same digest to a unique `verified-` tag.
A failed candidate remains unverified. Deploy by the printed digest. Publication
does not deploy a service, and this repository has no configured live target.
Candidate/registry retention and cleanup remain the repository owner's choice.
The workflow has not been executed as part of local scaffold verification.

[Parent guide](../README.md) · [Automation](../.github/workflows/README.md)
