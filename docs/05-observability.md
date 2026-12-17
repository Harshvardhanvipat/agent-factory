# Observability

**Status: Planned (#15). Nothing in this document is built yet.** It lists what will be
measured, so the design is agreed before the code. Fill it in as #15 lands.

## Today
- `/healthz` and `/readyz` exist for Kubernetes probes (see
  [03-software-design.md](03-software-design.md#6-health-probes)).
- No logging, metrics or tracing.

## Planned signals

| Signal | Examples | Why it matters for an AI platform |
|---|---|---|
| Logs | Structured JSON, one line per request, request id | Debugging; audit trail of agent actions (#11) |
| Metrics | Request rate, error rate, latency (p50/p95/p99) | The standard RED metrics for any service |
| AI metrics | Tokens in/out, cost per request, model id, tool calls per answer | LLM cost and behaviour are invisible without them |
| Quality | Eval score per release, citation rate | A model or prompt change can degrade answers with no errors |
| Traces | One trace across API, tool calls and the Claude API | Shows where latency goes in a multi-step answer |

## Open questions (decide in an ADR with #15)
- Tooling: OpenTelemetry for collection; Prometheus + Grafana or a hosted backend.
- SLOs: which latency and availability targets, measured over what window.
- What must never be logged (API keys, full prompts containing user data).
