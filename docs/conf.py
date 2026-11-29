"""Build the scaffold guides and canonical folder READMEs with Sphinx."""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

project = "Agentic Project Scaffold"
html_title = project
copyright = "2026, Agentic Engineering Platform contributors"
author = "Agentic Engineering Platform contributors"
extensions = [
    "myst_parser",
    "sphinx_design",
    "sphinxcontrib.mermaid",
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",
    "sphinx.ext.intersphinx",
    "sphinx.ext.doctest",
]
myst_fence_as_directive = ["mermaid"]
mermaid_config = {
    "theme": "neutral",
    "htmlLabels": False,
    "flowchart": {
        "useMaxWidth": True,
        "nodeSpacing": 48,
        "rankSpacing": 56,
    },
}
mermaid_width = "100%"
mermaid_height = "auto"
html_static_path = ["_static"]
html_css_files = ["diagrams.css", "guides.css"]
templates_path = ["_templates"]
html_sidebars = {
    "**": ["sidebar-collapse.html", "sidebar-nav-full.html"],
}
autosummary_generate = True
nitpicky = True
exclude_patterns = ["_build", "README.md", "**/README.md", "AGENTS.md", "**/AGENTS.md"]
html_theme = "pydata_sphinx_theme"
html_theme_options = {
    # Page links live in the expandable sidebar; keep the global header to
    # branding and utilities so the long toctree cannot wrap over itself.
    "navbar_center": [],
    "logo": {"text": "Agentic Scaffold"},
    "show_nav_level": 1,
    "navigation_depth": 3,
    "show_toc_level": 2,
    "search_bar_text": "Search platform docs...",
    "use_edit_page_button": True,
    "icon_links": [
        {
            "name": "GitHub",
            "url": "https://github.com/RichWolff/agentic-engineering-platform",
            "icon": "fa-brands fa-github",
        }
    ],
}
html_context = {
    "github_user": os.getenv(
        "GITHUB_REPOSITORY", "RichWolff/agentic-engineering-platform"
    ).split("/")[0],
    "github_repo": os.getenv(
        "GITHUB_REPOSITORY", "RichWolff/agentic-engineering-platform"
    ).split("/")[-1],
    "github_version": "main",
    "doc_path": "docs/",
}
html_context["repository_url"] = (
    "https://github.com/"
    + html_context["github_user"]
    + "/"
    + html_context["github_repo"]
)
html_theme_options["icon_links"][0]["url"] = html_context["repository_url"]
intersphinx_mapping = {}
if os.environ.get("SPHINX_INTERSPHINX"):
    intersphinx_mapping = {"python": ("https://docs.python.org/3", None)}
autodoc_typehints = "none"
autodoc_default_options = {"exclude-members": "model_config,model_fields"}
if os.environ.get("SPHINX_STRICT"):
    keep_warnings = True


def setup(app):
    """Include canonical folder guides before Sphinx discovers source files."""
    from scripts.folder_docs import generate_guides

    app.connect("builder-inited", generate_guides)
