"""Guard the rendered documentation's public entry points and diagrams."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.folder_docs import guide_name, maintained_directories  # noqa: E402

site = Path("docs/_build/html")
index = (site / "index.html").read_text(encoding="utf-8")
diagram_css = (site / "_static/diagrams.css").read_text(encoding="utf-8")
mermaid_config = Path("docs/conf.py").read_text(encoding="utf-8")

required_index_content = (
    "A Python 3.14 FastAPI project template",
    "getting-started/create-project.html",
    "getting-started/development.html",
    "architecture/patterns.html",
    "architecture/agent-boundaries.html",
    "architecture/ci-and-toolchain.html",
    "architecture/ontology.html",
    "folder-guides/root.html",
    "operations.html",
    "Search scaffold docs...",
)
missing = [text for text in required_index_content if text not in index]
if missing:
    sys.exit(f"Documentation home is missing expected content or links: {missing}")

header = index.split('<header id="pst-header"', maxsplit=1)[1].split(
    "</header>", maxsplit=1
)[0]
if "bd-navbar-elements" in header:
    sys.exit("Page navigation must not crowd the global header")
if "Agentic Scaffold" not in header:
    sys.exit("The compact global header must retain scaffold branding")
if not all(
    control in header for control in ("search-button__button", "theme-switch-button")
):
    sys.exit("The compact global header must retain search and theme controls")

primary_sidebar = index.split('<div id="pst-primary-sidebar"', maxsplit=1)[1].split(
    '<main id="main-content"', maxsplit=1
)[0]
required_sidebar_links = (
    "getting-started/create-project.html",
    "getting-started/development.html",
    "architecture/ontology.html",
    "folder-guides/index.html",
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

# Verify all guides are published from their canonical README include wrappers.

for directory in maintained_directories():
    name = guide_name(directory)
    wrapper = Path("docs/folder-guides") / (name + ".md")
    if "{include}" not in wrapper.read_text():
        sys.exit(f"Folder guide must include its canonical README: {directory}")
    if not (site / "folder-guides" / (name + ".html")).exists():
        sys.exit(f"Missing published folder guide: {directory}")

diagram_pages = (
    "architecture/data-flows",
    "architecture/ontology",
    "architecture/ci-and-toolchain",
    "foundations",
)
for page in diagram_pages:
    rendered = (site / (page + ".html")).read_text(encoding="utf-8")
    if '<pre data-zoom-id="' not in rendered:
        sys.exit(f"Missing zoom-enabled diagram in {page}")
    source = Path("docs", page + ".md").read_text(encoding="utf-8")
    for block in source.split("```{mermaid}")[1:]:
        code = block.split("```", maxsplit=1)[0]
        if "subgraph " not in code or not code.find("flowchart ") < code.find(
            "accTitle:"
        ) < code.find("accDescr:"):
            sys.exit(
                f"Diagram must group phases and place metadata after its type: {page}"
            )

required_styles = ("overflow-x: auto", "min-width: 40rem", "height: auto !important")
missing_styles = [style for style in required_styles if style not in diagram_css]
if missing_styles:
    sys.exit(f"Responsive Mermaid styles are missing: {missing_styles}")

if '"htmlLabels": False' not in mermaid_config or '"fontSize"' in mermaid_config:
    sys.exit("Mermaid must use measured SVG text labels at the default font size")

print("Documentation navigation, canonical folder guides, and diagrams are present.")
