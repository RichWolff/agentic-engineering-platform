# Documentation assets

Shared styles for readable Mermaid diagrams.

## Contents and boundaries

diagrams.css preserves natural SVG proportions and enables horizontal scrolling at narrow widths. guides.css lets definition tables scroll instead of squeezing words into unreadable columns. Keep assets specific to documentation rendering.

## Work here

Rebuild docs and inspect a diagram in a browser at desktop and narrow sizes after styling changes; a build alone cannot prove text is visible.

[Parent guide](../README.md) · [Shared instructions](../../AGENTS.md) · [Ontology](../../docs/architecture/ontology.md)

The diagram container reserves a toolbar row so fullscreen controls do not cover
subgraph headings on narrow screens. Fullscreen uses natural SVG proportions
and a readable minimum width instead of letterboxing. Inspect both scroll
extremes and open/close fullscreen after changes.
