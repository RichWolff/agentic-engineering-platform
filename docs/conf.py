from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

project = "Agentic Engineering Platform"
html_title = "Agentic Engineering Platform"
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
html_css_files = ["diagrams.css"]
templates_path = ["_templates"]
html_sidebars = {
    "**": ["sidebar-collapse.html", "sidebar-nav-full.html"],
}
autosummary_generate = True
nitpicky = True
exclude_patterns = ["_build"]
html_theme = "pydata_sphinx_theme"
html_theme_options = {
    # Page links live in the expandable sidebar; keep the global header to
    # branding and utilities so the long toctree cannot wrap over itself.
    "navbar_center": [],
    "logo": {"text": "Agentic Platform"},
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
    "github_user": "RichWolff",
    "github_repo": "agentic-engineering-platform",
    "github_version": "main",
    "doc_path": "docs/",
}
intersphinx_mapping = {}
if os.environ.get("SPHINX_INTERSPHINX"):
    intersphinx_mapping = {"python": ("https://docs.python.org/3", None)}
autodoc_typehints = "none"
autodoc_default_options = {"exclude-members": "model_config,model_fields"}
if os.environ.get("SPHINX_STRICT"):
    keep_warnings = True
