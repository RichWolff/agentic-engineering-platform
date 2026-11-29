---
orphan: true
---

# Understand the trust boundaries

Use the reference application to retrieve scoped public pages and produce cited
quotes. Treat objectives, URLs, website text, model output and MCP descriptions
as untrusted data. The application checks them at boundaries; development-agent
instructions and an evaluation pass do not grant runtime permission.

Start with the [offline demo and operations](operations.md). Before shared
hosting, put authentication, authorization, TLS, request-size/rate limits and an
outbound network policy around this **single-operator** application. It has no
login, tenant isolation, per-user artifact authorization or production perimeter.
Bind development and the optional local deployment to loopback.

```{mermaid}
flowchart TD
    subgraph input["Untrusted input"]
        data["Objectives + pages"]
    end
    subgraph checks["Trusted application code"]
        fetch["Fetch policy"] -->|"Snapshots"| verify["Evidence checks"]
    end
    subgraph output["User-owned output"]
        state[("State + artifacts")] -->|"References"| report["Cited JSON"]
    end
    input -->|"Input data"| checks
    checks -->|"Validated output"| output
```

The grouped flow shows who supplies data and who owns decisions. Network policy
runs before a connection; deterministic evidence checks run after extraction.
State and files remain in storage selected by the operator.

## What each boundary enforces

| Boundary | Implemented control | Operator responsibility |
| --- | --- | --- |
| HTTP request | Typed Pydantic contracts, forbidden unknown fields, bounded URLs/pages/depth/bytes/time/concurrency, fixed public error categories | Authenticate callers and set ingress body/rate limits; run one recovery owner |
| Public website | Exact allowed domains, HTTP(S) standard ports, no embedded credentials or sensitive query fields, safe URL normalization | Choose sites/objectives and review acceptable use; do not submit private data |
| DNS and TCP | All DNS answers checked during connection establishment; numeric approved IP passed to transport; original hostname retained for TLS SNI/certificate verification | Restrict outbound networking at the deployment boundary as additional protection |
| Redirect and robots | Every redirect rechecks scope/IP rules; robots and crawl-delay respected; unavailable robots fails closed except normal absent responses | Configure practical budgets; an allowed robots response is not legal/data-use approval |
| Retrieved bytes | Request/response/aggregate byte caps, redirect/time limits, bounded links/sitemap, text content types; compressed/binary responses rejected | Treat archives as untrusted; use a separate reviewed parser for additional formats |
| Model tool selection | Versioned registry selects only granted tools; evidence agent has only `research.collect` with `evidence.read` | Review trusted tool Python code and select minimal capabilities |
| Extracted claims | Typed structured output; every claim equals an exact quote from a known retrieved source | Assess truth, context, completeness and suitability; quotes can be wrong or malicious |
| MCP | Default deny, trusted executable profiles or approved HTTPS hosts, schema-hash approvals, payload/schema complexity/time limits | Review server/operator trust and its actual external effects |
| Stored data | External root/namespace checks, UUID artifact names, atomic files, known secret-field redaction in history/state | Own access, encryption, backups, retention, deletion and private-text minimization |

The native fetcher denies loopback, private, link-local, multicast, reserved,
IPv4-mapped/transition addresses and metadata destinations. A mixed public/private
DNS answer is rejected. There is no public `allow_private` request option.
Fixture transports are injected by trusted composition and never selected by a
caller-supplied URL. URL scope does not authorize broader network access.

## What the application agent can do

The evidence agent receives the objective and a read-only evidence capability
for already selected documents. It can call that capability and return typed
claims. It cannot acquire shell, filesystem mutation, arbitrary HTTP or additional
MCP tools by writing instructions into a page or model response.

This restriction comes from explicit registry/SDK composition, not from prompt
wording alone. Trusted Python tool implementations still run with their process's
permissions; this is not a Python execution sandbox. Development agents that edit
the repository are separate actors and need runner/environment restrictions.

Source instructions may appear as **quoted source data** in a report. The
extractive implementation does not detect every malicious sentence or resolve
semantic contradictions. Conflicting source statements remain separately cited.
Exact quote checks establish provenance, not independent truth or entailment.
Do not interpret a quoted instruction as an approved action.

## Model and provider data

`--fixture` uses controlled pages and the real Pydantic AI SDK with TestModel.
It needs no model credentials or public network access, and measures orchestration
rather than live-model accuracy. Ordinary native extraction makes no model call.
Live inference additionally requires explicit provider/model configuration and
`--use-model` (or API `use_model=true`).

The provider may receive the objective and evidence returned to the model. Only
send material permitted by your provider/data policy. Credentials are excluded
from settings dumps and never intentionally placed in prompts/history. Keep keys
in an external secret store or exported environment, not TOML or Git. Custom
provider endpoints are an operator trust choice: they receive any configured
credential. The native public-fetch SSRF rules do not apply to trusted provider
or approved MCP endpoint configuration.

## MCP is a separate authority decision

Discovery lists untrusted metadata and a schema hash; it never approves a call.
Approval pins a namespaced tool's schema snapshot. Changed schemas require a new
approval. The supported schema subset rejects regex/expensive recursive constructs
and bounds expansion before synchronous validation. Property names and literal
JSON values remain data, including names such as `type`, `title` and `pattern`.

Stdio launch uses a source-defined executable/argument profile with a minimal
child environment. HTTP uses explicitly permitted hosts, verified TLS, no
redirect following and no ambient proxy environment. A constructor-only local
HTTP exception supports controlled tests; it is not a public application option.
Keep servers trusted and isolate their processes: payload/time limits do not cap
a child process's memory or stop a remote server's independent work.

Optional MCP search returns candidate URLs to the native fetch guard. Approving
search does not approve its URLs. A remote browser/search service may already
have performed remote access; local checks cannot prove how that server fetched
its data. Review the server separately rather than assuming native DNS/IP
pinning extends across the MCP boundary.

## Storage, privacy and failure behavior

Enabling the research service with an explicit external root creates operational
SQLite state, completed-run history and source/report artifacts under its
`research` namespace. These are not automatic model recall or a vector database.
No runtime memory/data directory is created in the repository.

Known secret **field names** are redacted in history/state. Free text, objectives,
source text, URLs and artifact bytes can still contain private information.
Minimize/sanitize those inputs before use. Artifact storage is opaque and does
not encrypt or redact arbitrary content. API run inspection exposes stored
requests/checkpoints; artifact download is UUID based with attachment/nosniff
headers, but UUIDs are not authorization.

Public failures expose fixed categories and generated trace IDs, not raw
Pydantic inputs, filesystem paths, provider output or exception strings. Safe
metadata logs still need access control. Persisted checkpoints permit explicit
recovery, not exactly-once external effects or distributed worker fencing.
Stop the former worker before resuming an interrupted run.

## Evidence and reporting

The runtime evaluator exercises positive/missing/conflicting/injected evidence,
source identity/hash/URL/excerpt checks, permissions, SSRF, schema and budgets.
It saves measured results externally. A passing deterministic control does not
prove live-model accuracy, full injection resistance or independent approval.
See [evaluation usage](../folder-guides/evals/index.md) and the
[canonical reporting policy](../security.md).

Security-sensitive changes and remote publishing controls need independent human
review of the final SHA. Never include live secrets or private source documents
in a public issue or evaluation fixture.
