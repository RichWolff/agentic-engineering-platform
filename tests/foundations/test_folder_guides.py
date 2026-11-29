"""Check that README publication tolerates a project's evolving folder layout."""

from pathlib import Path
from types import SimpleNamespace
from typing import cast

import pytest
from sphinx.application import Sphinx

from scripts.folder_docs import generate_guides


def test_unwritten_folder_guide_does_not_block_docs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Publish available READMEs while a new folder has no guide yet."""
    (tmp_path / "README.md").write_text("# Example project\n")
    (tmp_path / "documented").mkdir()
    (tmp_path / "documented/README.md").write_text("# Documented code\n")
    (tmp_path / "new-feature").mkdir()
    (tmp_path / "docs").mkdir()
    monkeypatch.setattr("scripts.folder_docs.ROOT", tmp_path)
    monkeypatch.setattr(
        "scripts.folder_docs.maintained_directories",
        lambda: [Path("."), Path("documented"), Path("new-feature")],
    )
    app = cast(
        Sphinx,
        SimpleNamespace(
            srcdir=tmp_path / "docs",
            config=SimpleNamespace(html_context={"repository_url": ""}),
        ),
    )
    generate_guides(app)
    assert (tmp_path / "docs/folder-guides/root.md").exists()
    assert (tmp_path / "docs/folder-guides/documented/index.md").exists()
    assert not (tmp_path / "docs/folder-guides/new-feature/index.md").exists()
