# Documentation that explains the work

Documentation is part of a feature, not an appendix. It should help a reader
answer three questions: What am I trying to do? What happens to my data or
change along the way? What evidence tells me the outcome?

These standards apply to this scaffold and projects created from it. Every
maintained folder has a README; the root tree and published folder guides use
that same canonical content.

## Write a short, task-first story

- Start with the reader's goal and the outcome they should expect.
- Put the main path before edge cases and reference details.
- Explain each diagram in nearby prose; diagrams do not replace the story.
- Separate implemented behavior from planned behavior.
- Prefer one question and one short flow per diagram. Aim for about four to
  seven nodes, split larger systems into separate views, and use specific
  nouns for nodes and arrows.

## When a data-flow diagram is required

Add a Mermaid data-flow diagram whenever a feature changes how data or control
moves across a meaningful boundary, including:

- A caller, agent, service, or repository integration.
- A trust or permission boundary.
- A database, file, queue, or other persistent store.
- CI, release, deployment, or upgrade steps.
- Inputs that are transformed into reports, artifacts, or decisions.

The diagram must show the source, important transformation, and destination.
Label every arrow with the payload or event that moves. Show a data store or
trust boundary when it affects the reader's understanding. Keep implementation
details out unless they change the contract, risk, or outcome.

For a small internal refactor with no changed data or control boundary, update
the relevant API or developer docs without adding a diagram. Do not create a
diagram just to satisfy a checklist.

## Keep diagrams reviewable

Write Mermaid as text in the same version-controlled Markdown or reStructuredText
page as its explanation. Use flowcharts for data movement and reserve sequence
diagrams for interactions where order matters. Keep a diagram focused on one
audience and one flow. Use the same names for components that appear in code,
configuration, and tests. When the flow changes, update its diagram in the same
feature.

This repository uses MyST directive fences for Sphinx Mermaid rendering.
GitHub Mermaid fences use a different opening marker (`mermaid` rather than
`{mermaid}`); verify the renderer you intend to support. CI uses strict Sphinx
warnings so broken documentation references fail validation.

For browser readability, use the shared responsive Sphinx styling: keep one
flow per diagram and use Mermaid `subgraph`s to group phases that have separate
logic. Keep node and arrow labels short. Link phase groups to each other rather
than linking their internal nodes across groups; Mermaid may ignore a subgraph's
internal direction when its nodes connect outside that group. See the Mermaid
[subgraph direction guidance](https://mermaid.js.org/syntax/flowchart.html#direction-in-subgraphs).

Use the shared responsive Sphinx styling and let the SVG keep its natural aspect
ratio at the page's full content width. Keep Mermaid's measured label size;
increasing global font sizes can make text exceed the node shape. Enable zoom
or fullscreen for detail. On narrow screens, allow horizontal scrolling instead
of shrinking labels. After editing, build the docs and inspect the rendered page
in a browser at desktop and narrow viewport sizes. Confirm every word is visible,
nodes and arrows do not overlap, and the graph remains usable without relying on
zoom. CI checks diagram structure and styling but cannot detect visual
clipping. A successful Sphinx build alone is not a visual check; the agent must
inspect the browser rendering and report that check before handoff.

The CI documentation check also protects the home page's project summary and
direct setup/folder-guide links, plus the responsive styles and zoom controls
for the scaffold's diagrams. Update those checks when the site structure changes.

## Project documentation checklist

For this scaffold and each derived project:

1. Describe the reader's goal, supported path, and expected result.
2. Map source data, transformations, stores, and destinations for boundary
   changes.
3. Add a concise Mermaid data-flow diagram and explain what it shows.
4. Mark any manual or planned step so readers do not mistake it for enforced
   automation.
5. Build docs in CI and review the diagram with the code change.

See the [project customization guide](../getting-started/consumer-repositories.md)
for the initial integration steps.
