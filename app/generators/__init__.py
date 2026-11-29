"""Generate explicit working examples without discovering or enforcing a layout."""

import keyword
from pathlib import Path
import re
from typing import Literal

from app.generators.templates import component_source, component_test, component_docs
from app.integrations.mcp.contracts import MCPServerConfig

ComponentKind = Literal["tool", "skill", "workflow", "agent", "integration"]
_FOLDERS = {
    "tool": "tools",
    "skill": "skills",
    "workflow": "workflows",
    "agent": "agents",
    "integration": "integrations",
}


def _name(name: str) -> None:
    if re.fullmatch(r"[a-z][a-z0-9_]{0,39}", name) is None or keyword.iskeyword(name):
        raise ValueError(
            "name must be a lowercase Python module name of 1–40 characters"
        )


def _write(root: Path, files: dict[Path, str]) -> list[Path]:
    # Refuse all conflicts before making directories or writing the first file.
    # This is a local developer utility, not a hostile concurrent-filesystem sandbox.
    if root.is_symlink() or not root.is_dir():
        raise ValueError("project root must be an existing directory, not a symlink")
    root = root.resolve()
    for relative in files:
        target = root / relative
        if not target.is_relative_to(root):
            raise ValueError("output path escapes the project")
        if target.exists() or target.is_symlink():
            raise FileExistsError(target)
        for parent in target.parents:
            if parent == root:
                break
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise ValueError("output parent must be a directory without symlinks")
    written: list[Path] = []
    created: list[Path] = []
    try:
        for relative, content in files.items():
            target = root / relative
            missing = [parent for parent in target.parents if not parent.exists()]
            target.parent.mkdir(parents=True, exist_ok=True)
            created.extend(reversed(missing))
            with target.open("x", encoding="utf-8") as stream:
                written.append(target)
                stream.write(content)
    except Exception:
        for target in reversed(written):
            target.unlink(missing_ok=True)
        for directory in reversed(created):
            try:
                directory.rmdir()
            except OSError:
                pass
        raise
    return written


def generate_component(root: Path, kind: ComponentKind, name: str) -> list[Path]:
    """Write one typed executable example, tests and guide; refuse any overwrite.

    The caller explicitly chooses a conventional app subfolder. No existing
    files, registration, application composition or repository policy change.
    Run the returned test file, then register the capability in trusted Python.
    """
    _name(name)
    if kind not in _FOLDERS:
        raise ValueError("unknown component kind")
    folder = _FOLDERS[kind]
    module = f"app.{folder}.{name}"
    files = {
        Path("app") / folder / f"{name}.py": component_source(kind, name),
        Path("tests/generated")
        / f"test_{kind}_{name}.py": component_test(kind, module),
        Path("docs/generated-components")
        / f"{kind}-{name}.md": component_docs(kind, name),
    }
    guides = {
        Path("app")
        / folder
        / "README.md": f"# Application {folder}\n\nTyped {kind} examples. Register explicitly in application composition.\n\n[Parent guide](../README.md).\n",
        Path(
            "tests/generated/README.md"
        ): "# Generated behavior tests\n\nRun `uv run pytest tests/generated`. Tests exercise pure/synthetic functions and\nexplicit Pydantic AI TestModel calls; no credentials are required.\n\n[Parent guide](../README.md).\n",
        Path(
            "docs/generated-components/README.md"
        ): "# Generated component guides\n\nTask-first guides for explicitly generated examples. Link chosen pages in your\nSphinx navigation when adopting them. No files are auto-discovered as plugins.\n\n[Parent guide](../README.md).\n",
    }
    for relative, content in guides.items():
        target = root / relative
        if not target.exists() and not target.is_symlink():
            files[relative] = content
    return _write(root, files)


def generate_mcp_config(
    root: Path, name: str, *, profile: str = "synthetic"
) -> list[Path]:
    """Write disabled stdio configuration selecting a fixed synthetic profile.

    Trusted composition must separately map the profile to fixed executable and
    arguments and approve individual discovered descriptor hashes. This method
    never starts a process, resolves credentials, discovers tools or approves one.
    """
    if re.fullmatch(r"[a-z][a-z0-9-]{0,39}", name) is None or profile != "synthetic":
        raise ValueError("select a server slug and the fixed synthetic profile")
    config = MCPServerConfig(id=name, transport="stdio", stdio_profile=profile)
    files = {
        Path("config/mcp") / f"{name}.json": config.model_dump_json(indent=2) + "\n"
    }
    guide = Path("config/mcp/README.md")
    if not (root / guide).exists() and not (root / guide).is_symlink():
        files[guide] = (
            "# MCP server configuration\n\nGenerated examples remain disabled. Trusted composition maps `synthetic` to\na fixed command and approves exact tool hashes. Never place credentials or\nexecutable commands in these files. [Parent guide](../README.md).\n"
        )
    parent_guide = Path("config/README.md")
    if not (root / parent_guide).exists() and not (root / parent_guide).is_symlink():
        files[parent_guide] = (
            "# Explicit configuration examples\n\n[mcp/](mcp/README.md) contains disabled, fixed-profile MCP configuration data.\nLoad and enable settings only in trusted composition; keep credentials outside\nthese files. [Parent guide](../README.md).\n"
        )
    return _write(root, files)
