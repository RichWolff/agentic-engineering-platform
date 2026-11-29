# Native public web tools

Typed capabilities for reading public source material without executing its
instructions. Tools import contracts and injectable I/O ports, never routes,
workflows, or application agents.

## Contents

- `web.py`: Fetcher/FetchedPage contracts, WebPolicy, PublicWebFetcher, and a trusted in-memory FixtureTransport for offline examples.
- `web_network.py`: Connection-time public-IP approval, HTTPcore networking, manual redirect support, raw-body limits, and safe error categories.
- `web_text.py`: HTML text/title extraction, scoped links, hardened sitemap XML, deterministic chunks, and content hashing.

## Compose a bounded fetcher

```python
from app.tools.web import PublicWebFetcher, WebPolicy

async def read_page() -> str:
    """Fetch one public page using explicit scope and deterministic teardown."""
    async with PublicWebFetcher(WebPolicy(allowed_domains=("example.com",))) as fetcher:
        page = await fetcher.fetch("https://example.com/")
        return page.text
```

A workflow supplies the policy and chooses the transport. Request URLs cannot
change either. Scope uses exact normalized domains, HTTP port 80 or HTTPS port
443, and rejects credentials, ambiguous paths, and unsafe destinations. Each TCP
connection resolves and approves every DNS answer, then dials only a numeric
public address. HTTPS still verifies the original hostname and certificate.
Mapped/transition IPv6 and non-public addresses are denied; proxy environment
variables are not used. Redirects repeat scope, DNS, robots, and budget checks.

Robots policy defaults on and fails closed when unavailable; 404/410 means no
published rules. Crawl-delay/request-rate, per-origin spacing, total requests,
response/total bytes, redirects, and elapsed time are bounded. Compressed/binary
responses are rejected rather than decompressed without a bound. One instance
represents one crawl. Use `aclose()` or the async context manager after tasks
complete or are cancelled. It closes each HTTP exchange even when a body fails.

```{mermaid}
:zoom:

flowchart TB
accTitle: Scoped retrieval returns untrusted source evidence
accDescr: A workflow supplies a scoped URL. The transport approves public DNS addresses at connection time and reads bounded bytes. Extraction returns untrusted text with provenance instead of executing source instructions.
  subgraph request["1. Request"]
    direction LR
    workflow[Workflow] -->|URL| scope[Exact scope]
  end
  subgraph retrieve["2. Retrieve"]
    direction LR
    ip[Pin public IP] -->|HTTP GET| body[Bounded bytes]
  end
  subgraph output["3. Return"]
    direction LR
    text[Untrusted text] -->|source and hash| page[FetchedPage]
  end
  request -->|allowed URL| retrieve
  retrieve -->|validated response| output
```

FetchedPage contains the final canonical URL, title, normalized text, links,
raw-source SHA-256, retrieval time, content type, and byte count. These are data,
not instructions or permission grants. Workflows own overall page/depth budgets,
claim validation, and reporting. WebError exposes safe categories without raw
remote bodies, credentials, or exception messages. This is an unauthenticated
read-only crawler, not a browser login or unrestricted downloading capability.

For deterministic examples, inject `FixtureTransport({url: html})`; missing
robots.txt defaults to a synthetic 404. There is no public `allow_private` flag.
Real local socket tests inject a test-only transport composition; production
URL policy remains unchanged.

Run `uv run pytest tests/tools` for deterministic unit/security tests and real
local protocol tests marked integration. No outgoing public requests or model
credentials are required. [Parent guide](../README.md) ·
[Instructions](../../AGENTS.md) · [Ontology](../../docs/architecture/ontology.md)
