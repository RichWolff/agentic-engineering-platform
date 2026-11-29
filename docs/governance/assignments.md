# Project assignments and review evidence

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
integration. The registry is a manual record under control `BOOT-002`; it does not enforce
exclusive paths or inherit approvals into new projects.

## FastAPI scaffold conversion

- **Implementation owner:** Codex, assigned by Richard Wolff's implementation request.
- **Baseline SHA:** `e4505f844b33b84e2950920f22b204ae30bcaa7a`.
- **Allowed paths:** root project metadata and guidance; `app/`, `tests/`,
  `scripts/`, `docs/`, `.engineering/`, `.github/`, `.claude/`; removal of the
  legacy `src/` library. Shared configuration integration is part of this assignment.
- **Acceptance:** Python 3.14, runnable typed FastAPI service, preserved quality
  gates, canonical ontology/roles, README in every maintained folder, published
  folder guides, clean-checkout setup and recorded checks.
- **Status:** implemented on feature/fastapi-scaffold; independent approval pending.
- **TDD evidence:** with Python 3.14 and dependencies installed, the health
  tests first failed with `ModuleNotFoundError: app`; after implementation,
  `uv run pytest --cov=app` passes five tests with 100% application coverage.
- **Validation:** pre-commit, strict mypy, Ruff/Black, vulnerability audit,
  HTTP process startup, folder-tree checks, strict Sphinx, and published-guide
  checks pass. A separate clean Git checkout and fresh environment also pass
  setup, tests, typing, startup, and documentation checks.
- **Visual evidence:** Chromium inspected the homepage, root/folder guides,
  ontology, and health diagram at 1440px and 390px. Mermaid renders, labels fit
  in nodes, mobile diagrams scroll from left to right, and the mobile sidebar
  opens. Definition tables scroll to preserve readable text. Screenshots and
  measurements are local build artifacts under docs/_build/review.
- **Review limitation:** these are author checks, not independent governance
  approval. CI changes and template enablement await independent human review.
- **Migration/rollback:** legacy package consumers retain `v0.0.1`; new projects
  use the template. Revert this feature commit to restore the prior library.

## Local startup and root navigation fix

- **Owner:** Codex, assigned by Richard Wolff's reported localhost 404.
- **Baseline:** `c5b4ee345dffba42675936b288addeacd0607f84`.
- **Allowed paths:** `app/`, `tests/api/`, `README.md`, `docs/`, `scripts/smoke_service.py`.
- **Acceptance:** leave existing nginx on port 8000 alone; document port 8767;
  redirect the service root to API docs; verify the real root and health URLs.
- **Evidence:** confirmed nginx serves port 8000 and an unrelated application
  serves 8766. The starter runs on 8767. The root test failed with HTTP 404,
  then passed after the redirect; all six tests pass with 100% coverage.
  Strict mypy, pre-commit, Sphinx, folder/doc checks, and real startup/root/health
  probes pass. Chromium renders Swagger UI at the root destination at 1440px
  and 390px; screenshots are in docs/_build/review/service-*.png.
- **Status:** implemented on the scaffold feature branch; independent review pending.

## Scaffold guidance and configuration consistency

- **Owner:** Codex, assigned by Richard Wolff's scaffold consistency request.
- **Baseline:** `33afa8418e93cfea88e55fe7f0270c82f041032b`.
- **Allowed paths:** root guidance/configuration and lockfile; `.engineering/`,
  `.github/`, `.claude/`, `app/`, `tests/`, `docs/`, `scripts/check_docs_site.py`.
- **Acceptance:** active instructions, security policy, project metadata, local
  exclusions, pinned hooks, CI names, and docs describe the Python 3.14 FastAPI
  scaffold. Historical decisions remain explicitly historical. Keep independent
  review, secret checks, typing, tests, and documentation verification intact.
- **Validation:** Python 3.14 pre-commit hooks (including the new folder-guide
  hook), Ruff/Black, strict mypy, six tests/100% application coverage, real
  root/health startup, pip-audit, strict Sphinx, and local documentation-link
  checks pass. Ignore probes verify secrets/local state are excluded while
  sanitized examples and shared configuration remain eligible for Git.
- **Visual evidence:** Chromium reviewed the updated homepage, security page,
  root README guide, ontology, and health diagram at 1440px and 390px. The
  canonical security policy renders in Sphinx, current navigation is separated
  from historical decisions, and diagrams scroll on narrow pages.
- **Status:** implemented on the existing scaffold review branch; independent
  human approval pending. These checks are author evidence, not policy approval.

## Remote-browser preview access

- **Owner:** Codex, assigned by Richard Wolff's Safari connection failure.
- **Baseline:** `d4e0dcfd44eb6334a26c13a7877fe06a35800f8c`.
- **Allowed paths:** root README and `docs/`; local transient preview process.
- **Acceptance:** explain browser-local versus server-local localhost; provide
  remote access and persistent-preview commands; verify actual network URLs.
- **Evidence:** the prior foreground process had stopped. A transient user
  service now serves the preview independently of the chat; LAN and Tailscale
  HTTP requests reach /docs (200) and /health returns status ok. No firewall
  or router settings were changed. Host-specific addresses stay out of the template.
- **Validation:** pre-commit, six tests, strict Sphinx, folder-guide checks,
  and real LAN/Tailscale HTTP probes pass.
- **Status:** remote preview running; documentation implemented on the review
  branch; independent review pending.
