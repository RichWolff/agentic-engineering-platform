"""Guard the rendered documentation's public entry points and diagrams."""

from pathlib import Path
import sys


site = Path("docs/_build/html")
index = (site / "index.html").read_text(encoding="utf-8")
flows = (site / "architecture/data-flows.html").read_text(encoding="utf-8")
diagram_css = (site / "_static/diagrams.css").read_text(encoding="utf-8")

required_index_content = (
    "Python package of validated governance contracts",
    "getting-started/using-the-platform.html",
    "architecture/patterns.html",
    "New here?",
)
missing = [text for text in required_index_content if text not in index]
if missing:
    sys.exit(f"Documentation home is missing expected content or links: {missing}")

if flows.count('<pre data-zoom-id="') != 2:
    sys.exit("Expected both platform data-flow diagrams to have zoom controls")

required_styles = ("overflow-x: auto", "min-width: 36rem", "height: auto !important")
missing_styles = [style for style in required_styles if style not in diagram_css]
if missing_styles:
    sys.exit(f"Responsive Mermaid styles are missing: {missing_styles}")

print("Documentation entry points and responsive diagrams are present.")
