"""Publish canonical folder READMEs without maintaining duplicate guides."""

from __future__ import annotations

import os
import posixpath
import re
import subprocess
from pathlib import Path

from sphinx.application import Sphinx

ROOT = Path(__file__).resolve().parents[1]


def maintained_files() -> list[Path]:
    """Return tracked and new nonignored files, excluding deleted files."""
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    return sorted(
        {
            Path(name)
            for name in result.stdout.decode().split("\0")
            if name and (ROOT / name).is_file()
        }
    )


def maintained_directories() -> list[Path]:
    """Include every parent folder of maintained files, including the root."""
    return sorted({parent for file in maintained_files() for parent in file.parents})


def guide_name(directory: Path) -> str:
    """Map a folder to a collision-free published guide path."""
    return "root" if directory == Path(".") else directory.as_posix() + "/index"


def generate_guides(app: Sphinx) -> None:
    """Write ignored Sphinx wrappers that include each canonical README."""
    destination = Path(app.srcdir) / "folder-guides"
    destination.mkdir(exist_ok=True)
    # Remove stale wrappers after a folder is deleted or renamed.
    for old in destination.rglob("*.*"):
        if old.is_file():
            old.unlink()
    entries = []
    for directory in maintained_directories():
        readme = ROOT / directory / "README.md"
        if not readme.exists():
            raise ValueError(f"Missing folder guide: {readme.relative_to(ROOT)}")
        name = guide_name(directory)
        wrapper = destination / (name + ".md")
        wrapper.parent.mkdir(parents=True, exist_ok=True)
        content = [readme.read_text(encoding="utf-8")]
        resolve_readme_links(
            app,
            Path(os.path.relpath(readme, app.srcdir)),
            "folder-guides/" + name,
            content,
        )
        # Generated include content changes links only; the README stays canonical.
        include = wrapper.with_suffix(".inc")
        include.write_text(content[0], encoding="utf-8")
        wrapper.write_text(f"```{{include}} {include.name}\n```\n", encoding="utf-8")
        label = "Repository root" if directory == Path(".") else directory.as_posix()
        entries.append(f"   {label} <{name}>")
    (destination / "index.rst").write_text(
        "Folder guides\n=============\n\n"
        "These pages include the repository READMEs. Edit the original README "
        "to update both views.\n\n.. toctree::\n   :maxdepth: 1\n\n"
        + "\n".join(entries)
        + "\n",
        encoding="utf-8",
    )


def resolve_readme_links(
    app: Sphinx, relative_path: Path, parent_docname: str, content: list[str]
) -> None:
    """Resolve README-relative links to published pages or source files."""
    included = (Path(app.srcdir) / relative_path).resolve()
    if included.name != "README.md" or not parent_docname.startswith("folder-guides/"):
        return
    repository = str(app.config.html_context["repository_url"])

    def replace(match: re.Match[str]) -> str:
        label, target = match.groups()
        if ":" in target or target.startswith(("#", "/")):
            return match.group(0)
        path, separator, fragment = target.partition("#")
        resolved = (included.parent / path).resolve()
        if resolved.is_dir():
            resolved /= "README.md"
        if resolved.name == "README.md":
            directory = resolved.parent.relative_to(ROOT)
            doc = "folder-guides/" + guide_name(directory)
        elif resolved.is_relative_to(Path(app.srcdir)) and resolved.suffix in {
            ".md",
            ".rst",
        }:
            doc = resolved.relative_to(Path(app.srcdir)).with_suffix("").as_posix()
        else:
            if not repository:
                return label
            source = resolved.relative_to(ROOT).as_posix()
            return f"[{label}]({repository}/blob/main/{source}{separator}{fragment})"
        relative = posixpath.relpath(doc, posixpath.dirname(parent_docname))
        suffix = ".rst" if (Path(app.srcdir) / (doc + ".rst")).exists() else ".md"
        return f"[{label}]({relative}{suffix}{separator}{fragment})"

    content[0] = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", replace, content[0])
