"""Guard the rendered documentation's public entry points and diagrams."""

import sys
from pathlib import Path

site = Path("docs/_build/html")
index = (site / "index.html").read_text(encoding="utf-8")
diagram_css = (site / "_static/diagrams.css").read_text(encoding="utf-8")
mermaid_config = Path("docs/conf.py").read_text(encoding="utf-8")

required_index_content = (
    "A Python governance-contract library",
    "getting-started/using-the-platform.html",
    "getting-started/developing-the-platform.html",
    "architecture/patterns.html",
    "architecture/agent-boundaries.html",
    "architecture/ci-and-toolchain.html",
    "does not run or sandbox agents",
    "Search platform docs...",
    "Edit on GitHub",
)
missing = [text for text in required_index_content if text not in index]
if missing:
    sys.exit(f"Documentation home is missing expected content or links: {missing}")

header = index.split('<header id="pst-header"', maxsplit=1)[1].split(
    "</header>", maxsplit=1
)[0]
if "bd-navbar-elements" in header:
    sys.exit("Page navigation must not crowd the global header")
if "Agentic Platform" not in header:
    sys.exit("The compact global header must retain platform branding")
if not all(
    control in header
    for control in ("search-button__button", "theme-switch-button", "navbar-icon-links")
):
    sys.exit("The compact global header must retain search, theme, and GitHub controls")

primary_sidebar = index.split('<div id="pst-primary-sidebar"', maxsplit=1)[1].split(
    '<main id="main-content"', maxsplit=1
)[0]
required_sidebar_links = (
    "getting-started/using-the-platform.html",
    "getting-started/developing-the-platform.html",
    "architecture/patterns.html",
    "architecture/agent-boundaries.html",
)
missing_sidebar_links = [
    link for link in required_sidebar_links if link not in primary_sidebar
]
if missing_sidebar_links:
    sys.exit(
        f"The sidebar is missing primary developer navigation: {missing_sidebar_links}"
    )

required_theme_assets = ("pydata-sphinx-theme.css", "sphinx-design.min.css")
missing_assets = [asset for asset in required_theme_assets if asset not in index]
if missing_assets or index.count("sd-card-hover") != 4:
    sys.exit("Documentation home must render four task cards with the responsive theme")

if '"pydata_sphinx_theme"' not in Path("docs/conf.py").read_text(encoding="utf-8"):
    sys.exit("Documentation must use the PyData Sphinx Theme")

diagram_pages = {
    "architecture/data-flows.html": 2,
    "architecture/agent-boundaries.html": 1,
    "architecture/ci-and-toolchain.html": 1,
}
for page, expected_count in diagram_pages.items():
    rendered = (site / page).read_text(encoding="utf-8")
    if rendered.count('<pre data-zoom-id="') != expected_count:
        sys.exit(f"Expected {expected_count} zoom-enabled diagrams in {page}")

diagram_sources = {
    "docs/architecture/data-flows.md": 7,
    "docs/architecture/agent-boundaries.md": 4,
    "docs/architecture/ci-and-toolchain.md": 3,
}
for page, expected_count in diagram_sources.items():
    source = Path(page).read_text(encoding="utf-8")
    if source.count("subgraph ") != expected_count:
        sys.exit(f"Expected {expected_count} Mermaid subgraphs in {page}")
    for block in source.split("```{mermaid}")[1:]:
        code = block.split("```", maxsplit=1)[0]
        diagram_start = code.find("flowchart ")
        title = code.find("accTitle:")
        description = code.find("accDescr:")
        if not diagram_start < title < description:
            sys.exit(f"Mermaid accessibility metadata must follow its type in {page}")

required_styles = ("overflow-x: auto", "min-width: 40rem", "height: auto !important")
missing_styles = [style for style in required_styles if style not in diagram_css]
if missing_styles:
    sys.exit(f"Responsive Mermaid styles are missing: {missing_styles}")

if '"htmlLabels": False' not in mermaid_config or '"fontSize"' in mermaid_config:
    sys.exit("Mermaid must use measured SVG text labels at the default font size")

print("Documentation entry points and responsive diagrams are present.")
