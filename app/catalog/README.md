# Build an offline capability reference

`build_catalog()` returns explicit versioned CapabilityRegistry metadata without
starting connectors, discovering MCP tools, fetching pages, or creating a model.
Each manifest includes JSON schemas, permissions, effects, timeout, and a docs
reference. `research.collect` is derived from the actual SDK ToolRegistry. Other
research IDs identify native skills or logical workflow phases; descriptive
metadata does not register executable tools or grant authorization.

```python
from pathlib import Path
from app.catalog import build_catalog, generate_reference

registry = build_catalog()
paths = generate_reference(Path("docs/_generated"))
```

`generate_reference` writes deterministic capabilities.json, per-capability
input/output JSON schemas, capabilities.md and research-flow.md. The output is
derived build content and may be regenerated. Choose a trusted disposable build
directory; source generation in app/generators separately refuses overwrites.
No timestamps, local settings, credentials or live MCP metadata enter the output.
Root Sphinx integration can link these generated pages and also publish actual
FastAPI OpenAPI and Typer help; this module does not import the application CLI.

contracts.py documents phase handoffs and the composed fetch/artifact calls.
Synthetic integration entries describe adapter metadata/lifecycle extension
ports, not a universal execute method. Test the output without external services:
`uv run pytest tests/generation/test_catalog.py`.

[Parent guide](../README.md) · [Component generator](../generators/README.md).
