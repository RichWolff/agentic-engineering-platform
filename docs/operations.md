# Run and own the service

## Start and verify

Use Python 3.14+ and the committed lockfile. From the project root:

```sh
uv sync --locked --no-default-groups
uv run --no-default-groups uvicorn app.main:app --host 0.0.0.0 --port 8767
curl --fail http://127.0.0.1:8767/health
```

Open `http://127.0.0.1:8767/` to reach the API docs through a redirect.
Keep the server running while browsing. Expect HTTP 200 from `/health` and `{"status":"ok"}`. This checks process liveness only.
Uvicorn's default logs go to the process output streams; capture stdout/stderr
with your service manager. Development uses `--reload`; ops startup omits it.
Stop a foreground server with Ctrl+C; service managers should send SIGTERM and
wait for graceful shutdown before forcing termination.

## Browse from another computer

Use localhost URLs only in a browser running on the Uvicorn host. For a browser
on another computer, use the server's reachable LAN/Tailscale IP with port 8767
when the server binds to `0.0.0.0`. For example, replace SERVER-IP in
`http://SERVER-IP:8767/`; do not enter `0.0.0.0` as the remote browser address.

Alternatively, bind Uvicorn to `127.0.0.1` and create an SSH tunnel from the
browser's computer: `ssh -N -L 8767:127.0.0.1:8767 user@server`. Replace the SSH
login, keep the tunnel open, and browse `http://127.0.0.1:8767/` locally.

## Keep a preview running

A foreground process started by an agent session may stop when that session
ends. On a Linux host with an active systemd user manager, this transient
service keeps a development preview independent of the launching terminal:

```sh
uv sync --locked --no-default-groups
systemd-run --user --unit=my-project-preview \
  --working-directory="$PWD" --property=Restart=on-failure \
  "$PWD/.venv/bin/python" -m uvicorn app.main:app \
  --host 0.0.0.0 --port 8767
systemctl --user status my-project-preview.service
journalctl --user -u my-project-preview.service -n 50
```

Use an unused unit name and port. To stop it, run
`systemctl --user stop my-project-preview.service`. This transient preview is
not installed for automatic startup at boot; it depends on the user manager
remaining available. Permanent supervision and access controls belong to the
project's deployment setup. Bind to localhost instead when using an SSH tunnel.

## Configuration and diagnosis

The starter requires no environment variables, credentials, database, or model
provider. Host/port are Uvicorn command options. Binding `0.0.0.0` listens on all
interfaces: place any shared deployment behind your chosen TLS/access control
and process supervisor. Deployment infrastructure is project-specific.

- Connection refused: inspect server startup logs and the configured host/port.
- Port already in use: select another unused port and update your browser URL.
  Port 8000 may serve an existing nginx instance; do not stop unrelated services.
- nginx 404 instead of API docs: check that you opened Uvicorn's port (8767 by
  default here). An nginx response is not this FastAPI server's response.
- Browser on another computer: localhost refers to the browser's computer;
  configure port forwarding or an SSH tunnel to the Uvicorn host.
- Python version error: install 3.14 and re-sync the lockfile.
- Unexpected health JSON: verify the running commit, restart, and repeat the probe.
- A future dependency outage: add a separate readiness contract; do not redefine
  this liveness endpoint silently.

See [the security policy](security.md) for exposure, private reporting, and
agent/tool permission boundaries. Keep local credentials and logs out of Git.

## Roll back

Record the deployed commit before updates. In an isolated checkout, select the
previous known-good commit, sync its lockfile, restart the service, and repeat
the health probe. The health API has no persistent data or schema migrations. Optional external
run history uses typed JSON; preserve it before changes to that schema.
Future projects must document data compatibility before rollback. See
[CI evidence](architecture/ci-and-toolchain.md) and [project setup](getting-started/create-project.md).


## Optional foundation settings

The health API ignores model/history settings. Future runners must explicitly
construct them using [the foundation guide](foundations.md). Model SDKs install
with `uv sync --locked --group models`; choose provider, model, endpoint, and
credentials explicitly. Never log settings or raw provider errors.

Run history defaults off and requires an external root plus project namespace.
A successful write prunes expired records; `python -m app.memory purge` previews
cleanup and `--apply` performs it. Protect the directory and backups with your
chosen access/retention policy. Disabling history stops writes, not existing
backups. No history is automatically recalled into prompts.


Artifact storage is also opt-in. Set the SCAFFOLD_ARTIFACTS_ENABLED/ROOT/PROJECT
variables, or supply ArtifactSettings directly. app/resources.py composes these
with provider and history settings for the explicit reference workflow. Users own artifact
access, backups, and deletion; history cleanup never deletes artifact files.
See the foundation guide for a complete configuration and reference handoff.


## Local application commands

Run `uv run agentctl doctor` for credential-free configuration diagnostics and
`make verify` for standard local checks. `make test-integration` selects owned
disposable container/database tests. `docker compose up --build` starts the core
service bound to localhost; use `docker compose down` without deleting volumes
to stop it. The postgres profile needs an explicitly supplied local database
password. No remote registry, staging, production or GitHub settings are changed.

For application state, research runs, manual schedules, image deployment and
recovery, use the [application operations runbook](application/operations.md).
