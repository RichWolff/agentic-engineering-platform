# Trace a health request

An operator wants to know whether the service process can answer HTTP. Start
Uvicorn, request `/health`, and expect HTTP 200 with `{"status":"ok"}`.

```{mermaid}
:zoom:

flowchart TB
accTitle: Implemented FastAPI health request
accDescr: An operator sends an HTTP request to FastAPI. The health handler returns a validated Pydantic response as JSON.
  subgraph client["1. Probe"]
    direction LR
    operator[Operator] -->|GET /health| request[HTTP request]
  end
  subgraph service["2. Handle"]
    direction LR
    route[FastAPI route] -->|status ok| contract[HealthResponse]
  end
  subgraph result["3. Observe"]
    direction LR
    response[HTTP 200 JSON] -->|status ok| check[Process is live]
  end
  client -->|HTTP request| service
  service -->|validated response| result
```

This is liveness, not database readiness or proof an LLM provider works. The
core health route needs no external service. Explicit research composes
external state, artifacts and optional models/MCP; see the
[research data flow](../application/quickstart.md). See
[the ontology](ontology.md) before adding orchestration and [operations](../operations.md)
for commands and failure diagnosis.
