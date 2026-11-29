# R4 research evidence (in progress)

Owner: root implementation; original input plan .planning/.

- Native skill tests first failed collection for absent app/contracts/research.py
  (exit2), then five passed. A separate relevance regression failed because an
  unrelated document's statement was included; filtering nonmatching lexical
  evidence made that test pass. This is lexical matching, not semantic accuracy.
- Actual evidence-agent tests first failed for missing app/agents/research.py
  (exit2). After implementation, the real Pydantic AI TestModel executed the
  registered research__collect tool once and returned typed quotes; model-double
  requests=2. Unsupported FunctionModel claims failed deterministic verification.
- The no-live-model guard test first reached intercepted SDK HTTP and failed
  (exit1; all transports intercepted, no actual network/billing). Adding the
  default autouse ALLOW_MODEL_REQUESTS=False fixture made it pass before HTTP.
- Workflow e2e tests are currently RED for missing app/workflows/research.py;
  no end-to-end report, API, CLI or artifact success is claimed yet.
- Raw red logs are disposable /tmp/agent-research-skills-red.log and
  /tmp/agent-offline-default-red.log. Final green/review evidence follows.
