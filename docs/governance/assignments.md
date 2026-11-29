# Bootstrap assignment registry

## Feature assignment history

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
- **Approval evidence:** Richard Wolff (project manager) directed publication
  on 2026-11-29 after receiving the exact candidate SHA above.
- **Integration:** `bb22faffc2db22e332aa3bdc1594893b336430ac` on `main`.
- **CI:** [platform checks passed](https://github.com/RichWolff/agentic-engineering-platform/actions/runs/46261996884).
- **Pages:** [documentation deployed](https://github.com/RichWolff/agentic-engineering-platform/actions/runs/46261996779).
- **Browser review:** A browser-control tool was unavailable in this session.
  The published HTML confirms that page navigation is in the sidebar and the
  header retains only the brand and utility controls; pixel-level desktop and
  narrow-width inspection remains outstanding.
- **Status:** integrated and published; browser visual inspection pending

The engineering project manager must add each assignment before work begins,
including owner, exact allowed paths, baseline SHA, acceptance criteria, and
status. Record independent approval against the final immutable SHA before
integration. This manual registry is temporary under exception `BOOT-002`.
