# Documentation helpers and service smoke test

Small utilities supporting a starter project, without scaffold-conformance checks.

- `folder_docs.py`: Publishes the READMEs that exist as Sphinx folder guides. New folders without a README do not block the build.
- `repository.py`: Derives optional GitHub source links from the current checkout.
- `smoke_service.py`: Starts a temporary ASGI process and probes the service.
- `smoke_generated_project.py`: Initializes an owned downstream checkout, bootstraps, runs verification and the cited fixture demo; optional disposable container tests. Stops on failures and refuses existing destinations.

Build docs with `uv run sphinx-build -W -b html docs docs/_build/html`.
Run `uv run python scripts/smoke_service.py` to check real HTTP startup.
There is no script checking folder layout, task/skill metadata, or site design
before a project can ship. Adapt the helpers and CI to your own application.

[Parent guide](../README.md) · [Instructions](../AGENTS.md)

Makefile provides the standard command entry points; agentctl doctor validates
configuration without contacting providers. No scaffold-conformance checks return.
