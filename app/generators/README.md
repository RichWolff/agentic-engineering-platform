# Generate an editable component

Use `generate_component(root, kind, name)` after initializing a project. Choose
tool, skill, workflow, agent, or integration and a lowercase Python module name.
The return value lists every file created so you can review or remove them.

```python
from pathlib import Path
from app.generators import generate_component

paths = generate_component(Path.cwd(), "tool", "normalize_customer_text")
```

Run the generated test under tests/generated, then adapt the implementation and
wire it in trusted composition. Tool and agent examples register a real typed
Pydantic AI tool and require an explicitly injected model. Their TestModel tests
make real SDK calls without a live provider. Skills and workflows are pure;
integration examples use the existing in-memory synthetic adapter with cleanup.
These examples normalize whitespace and count words; they do useful local work.

The generator writes source under the selected app subfolder, a uniquely named
behavior test, and a docs/generated-components guide. Existing source, tests and
guides are preserved. All output conflicts and symlink parents are checked before
writes. I/O failure removes newly created partial files and owned empty folders.
Use an ordinary trusted working tree; this is not a concurrent filesystem sandbox.

`generate_mcp_config(root, "local-demo")` emits disabled JSON selecting only the
fixed synthetic profile. Administrators separately map this profile to fixed
executable arguments and approve individual tool hashes. Generation never starts
MCP, grants tools, resolves secrets, adds routes, or changes existing composition.

[examples/](examples/README.md) contains packaged Python text templates, so no
formatter/template-engine runtime dependency is needed. Run
`uv run pytest tests/generation` for actual generated-project and refusal tests.
Generated docs and files are editable starting points, not shipping validators.

[Parent guide](../README.md) · [Offline catalog](../catalog/README.md).
