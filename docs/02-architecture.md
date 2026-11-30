# Architecture (v0)

GitHub renders the Mermaid diagram below directly. Edit it as the design evolves,
and record why in an ADR.

```mermaid
flowchart LR
  subgraph Users
    SE[Squad engineers]
    RP[Risk partner]
  end

  subgraph Factory[Agent Factory]
    INC[Incubator]
    PIPE[Release pipeline - CI]
    EV[Eval harness and LLM judge]
    MK[Skills marketplace]
    CT[Control tower dashboard]
  end

  subgraph App[First customer - ISM assistant]
    ING[Ingestion and chunking] --> VS[(Vector index)]
    API[Q and A API with citations] --> VS
  end

  LLM[Claude API]

  INC --> PIPE --> EV
  EV -- pass --> MK
  EV -- fail --> INC
  SE --> MK
  API --> LLM
  EV --> LLM
  PIPE --> CT
  MK --> CT
  RP --> CT
```

## Components
| Component | Responsibility | Status |
|---|---|---|
| Ingestion | Parse, chunk and embed source documents | not started |
| Q and A API | Retrieve, answer, cite | not started |
| Eval harness | Datasets, runner, LLM judge, regression gate | not started |
| Release pipeline | Tests, security scans, eval gate, promotion | not started |
| Control tower | Adoption, quality, cost, SLO view | not started |
| Infra | Terraform, Kubernetes, Argo CD | not started |

## Cross-cutting concerns
- Security: secrets handling, least privilege, scanning, prompt-injection tests
- Observability: latency, token cost, error rate, eval score over time
- Governance: audit log of agent actions, human confirmation for risky steps
