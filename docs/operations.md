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
the health probe. The starter has no persistent data or schema migrations.
Future projects must document data compatibility before rollback. See
[CI evidence](architecture/ci-and-toolchain.md) and [migration](migration.md).
