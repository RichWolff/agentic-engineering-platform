# Engineering checks and docs support

Small repository utilities used locally and by CI.

## Contents and boundaries

check_structure.py verifies folder guides/tree locally and through pre-commit; folder_docs.py publishes canonical READMEs; check_docs_site.py guards the rendered site; smoke_service.py probes a real server; check_scaffold.py validates typed task/role/skill references; repository.py derives source links from CI identity or git origin.

## Work here

Run scripts from the repository root via `uv run python scripts/<name>.py`. Build Sphinx before checking the rendered docs. The smoke check needs localhost sockets.

[Parent guide](../README.md) · [Shared instructions](../AGENTS.md) · [Ontology](../docs/architecture/ontology.md)
