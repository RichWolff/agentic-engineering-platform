# R4.1 public web tools — execution evidence

Scope: native public fetch, links/sitemap, text/chunk/hash helpers, trusted fixtures,
and the associated R5.1 security boundary cases. Research planning/agents/report
synthesis and global release acceptance belong to the root integration slice.
Baseline: R1 commit 557db02, isolated feature/public-web-tools worktree.

## Test-first records

1. Initial RED: `.venv/bin/python -m pytest tests/tools/test_web.py -q` exited 2
   because app.tools.web did not exist. Tests already described scoped retrieval,
   extraction, robots, redirect, byte/request, and response-error behavior.
2. Initial GREEN: the same command passed 22 tests after the minimal native slice.
3. Lifecycle RED: `test_fetcher_closes_its_transport_and_cannot_be_reused` exited 1
   with AttributeError for missing aclose. Added explicit teardown/context manager;
   the focused suite then passed 23 tests.
4. Header-case RED: `test_fixture_headers_follow_case_insensitive_http_semantics`
   exited 1 because Content-Type was ignored and title was empty. Fixture header
   normalization fixed it; the suite passed 24 tests.
5. Security RED: the crawl-delay and dot-segment tests together exited 1 with two
   failures: first content request ignored newly discovered crawl-delay, and
   /public/../private was not canonical before robots checking. Applied the new
   robots delay before first content IO and normalized/rejected ambiguous paths;
   all 44 then-existing tool tests passed.
6. Connection/TLS/real-local protocol tests were added as characterization and
   integration verification of that implementation; they passed first execution.
   No retrospective red failure is claimed for those tests.

## Final focused verification

- `.venv/bin/python -m pytest tests/tools -q --cov=app.tools --cov-report=term-missing --cov-fail-under=90`:
  65 passed; 96.77% combined statement/branch coverage; 389/398 statements covered.
- `.venv/bin/python -m mypy app/tools tests/tools`: no issues in 8 files.
- `.venv/bin/python -m ruff check app/tools tests/tools`: passed.
- `.venv/bin/python -m black --workers 1 app/tools tests/tools`: passed after formatting.
- `.venv/bin/python -m bandit -q -r app/tools`: passed.
- Real integration tests retrieve synthetic HTTP and observe socket closure on
  cancellation using only test-owned ephemeral local listeners. No outgoing
  public site request, paid model call, credential, or remote setting is used.

## Security and operational evidence

Tests verify mixed/private/mapped/transition DNS rejection before dialing, fresh
approval on redirect/rebinding, numeric-IP-only backend delegation, original
TLS SNI and certificate-validation context, proxy environment avoidance, robots
failure/denial/delay, raw byte limits, compressed content rejection, safe errors,
request exhaustion, teardown, and untrusted source instructions remaining data.
Sitemap parsing uses defusedxml; root integrates its runtime and typing deps.
HTTPcore's public backend interface is documented at
https://www.encode.io/httpcore/network-backends/ . TLS itself is delegated to
HTTPcore; local wire tests are HTTP and TLS identity tests use recorded streams.
No live public TLS or live-model performance verification is claimed.

The transport creates and closes a pool per raw request, with no mutation retry,
automatic redirect, proxy inheritance, cookie/auth session, or browser execution.
The caller owns one fetcher per crawl and closes it after tasks finish/cancel.
To roll back, restore this source slice; no stored schema or user data is changed.
Independent exact-SHA/security/product review remains pending root integration.

## Documentation review

Strict Sphinx (`SPHINX_STRICT=1 .venv/bin/sphinx-build -q -W -b html docs
docs/_build/html`) passed. Chromium rendered the published tool README at
1440px and 390px; inspected screenshots show readable labels, subgraph phase
layout, and horizontal phone scrolling without document overflow. Screenshots
are ignored local build artifacts under docs/_build/review-web. This is author
visual verification, not independent UX approval.

Full preserved R1 regression: `.venv/bin/python -m pytest --cov=app
--cov-report=term-missing -q` passed 132 tests, with the one explicit container
test deselected by the existing default marker expression; 93.05% combined
application coverage. Container verification itself is owned by the root R1/R5
slice, not claimed by these tool tests. Full mypy/Ruff and scoped Bandit passed.
