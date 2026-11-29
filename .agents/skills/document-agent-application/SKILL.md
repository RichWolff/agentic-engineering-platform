---
name: document-agent-application
description: Update application guides, folder READMEs, generated references or Mermaid diagrams for developer and ops task completion.
---

# Document agent application

Read docs/governance/documentation-standards.md and the affected implementation/tests. The staff behavioral UX/UI role owns the frontend AND documentation journey; engineers verify technical and operational accuracy.

Lead with the task, a copyable working command and the observable outcome. Explain the reason for each boundary and link to exact configuration/contracts. Separate offline fixtures, explicit live capabilities and unavailable production setup.

For generated reference behavior, write/run a failing deterministic generation test first. Keep catalogs, schemas, API and CLI help offline. Run `agentctl docs generate` and strict Sphinx; do not invent scaffold/layout shipping validators.

Use small Mermaid data flows with subgraphs for phases, short labels and labeled arrows. Keep related detail in prose. Inspect actual rendered pages at desktop and narrow widths: every word visible, no overlap, horizontal scrolling instead of shrinking. A successful build alone is not visual evidence.

Update affected folder guides and root tree; run `make verify`. Report unexecuted browser checks honestly.
