"""Guard the rendered documentation's public entry points and diagrams."""

import sys
from pathlib import Path

site = Path("docs/_build/html")
index = (site / "index.html").read_text(encoding="utf-8")
flows = (site / "architecture/data-flows.html").read_text(encoding="utf-8")
diagram_css = (site / "_static/diagrams.css").read_text(encoding="utf-8")

required_index_content = (
    "Python package of validated governance contracts",
    "getting-started/using-the-platform.html",
    "architecture/patterns.html",
    "architecture/agent-boundaries.html",
    "architecture/ci-and-toolchain.html",
    "New here?",
)
missing = [text for text in required_index_content if text not in index]
if missing:
    sys.exit(f"Documentation home is missing expected content or links: {missing}")

diagram_pages = {
    "architecture/data-flows.html": 2,
    "architecture/agent-boundaries.html": 1,
    "architecture/ci-and-toolchain.html": 1,
}
for page, expected_count in diagram_pages.items():
    rendered = (site / page).read_text(encoding="utf-8")
    if rendered.count('<pre data-zoom-id="') != expected_count:
        sys.exit(f"Expected {expected_count} zoom-enabled diagrams in {page}")

required_styles = ("overflow-x: auto", "min-width: 36rem", "height: auto !important")
missing_styles = [style for style in required_styles if style not in diagram_css]
if missing_styles:
    sys.exit(f"Responsive Mermaid styles are missing: {missing_styles}")

print("Documentation entry points and responsive diagrams are present.")
