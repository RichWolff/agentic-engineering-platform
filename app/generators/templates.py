"""Load packaged editable examples; runtime needs no formatter or template engine."""

from importlib.resources import files


def component_source(kind: str, name: str) -> str:
    """Render a fully typed source example from a bundled, reviewed template."""
    return _example(kind, "module").replace("__NAME__", name)


def component_test(kind: str, module: str) -> str:
    """Render executable behavior tests, including actual registered SDK calls."""
    return _example(kind, "test").replace("__NAME__", module.rsplit(".", 1)[-1])


def _example(kind: str, category: str) -> str:
    if kind not in {"tool", "skill", "workflow", "agent", "integration"}:
        raise ValueError("unknown component kind")
    return (
        files("app.generators")
        .joinpath("examples", f"{kind}.{category}.py.txt")
        .read_text(encoding="utf-8")
    )


def component_docs(kind: str, name: str) -> str:
    """Explain how to run, register, adapt and remove the generated component."""
    return f"""---
orphan: true
---

# {name}: {kind} example

Normalize typed input text and count its words. Run the example's behavior tests:

```console
uv run pytest tests/generated/test_{kind}_{name}.py
```

`app/{kind}s/{name}.py` owns the input/output
contracts and implementation. It is editable source; review it, adapt its behavior,
and register it explicitly in trusted application composition. Generating files
does not enable a route, model profile, remote tool, workflow or permission.

The skill and fixed workflow are pure functions. The integration uses in-memory
synthetic data with explicit lifecycle cleanup. The agent/tool use a registered
Pydantic AI tool, injected model, typed dependencies and request/tool budgets.
Their tests use TestModel, which verifies SDK wiring, not model quality.

```{{mermaid}}
:zoom:

flowchart TB
accTitle: Typed text becomes normalized output
accDescr: Bounded input text passes through local whitespace normalization and word counting before returning typed text and count.
  subgraph input["Typed input"]
    request[Bounded text]
  end
  subgraph behavior["Local behavior"]
    normalize[Normalize whitespace] -->|clean text| count[Count words]
  end
  subgraph output["Typed output"]
    result[Text and count]
  end
  input -->|validated request| behavior
  behavior -->|validated result| output
```

Link this page in your Sphinx navigation if useful. No storage or credentials
are needed. To roll back, remove the returned generated files and any explicit
composition references you later add. Existing files are never overwritten.

[Project documentation](../index.md).
"""
