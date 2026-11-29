# Bootstrap assignment registry

## Active feature assignments

### Docs navigation header overflow

- **Owner:** Richard Wolff (project manager / requestor)
- **Baseline SHA:** `9d37e98796be7b8c8bd1b2f6ffffd5bca3657d4f`
- **Allowed paths:** `docs/conf.py`, `docs/_templates/sidebar-nav-full.html`,
  `docs/governance/assignments.md`, `scripts/check_docs_site.py`
- **Acceptance criteria:** Keep documentation-page links in the expandable
  sidebar instead of the global horizontal header; keep search, theme, and
  GitHub controls usable without overlap; retain the full toctree on desktop
  and mobile; pass strict Sphinx and docs-site checks; visually inspect at
  desktop and narrow widths before approval.
- **Status:** implementation complete; pending independent review and
  desktop/narrow-browser visual inspection

The engineering project manager must add each assignment before work begins,
including owner, exact allowed paths, baseline SHA, acceptance criteria, and
status. Record independent approval against the final immutable SHA before
integration. This manual registry is temporary under exception `BOOT-002`.
