# Architecture (v0)

## Picture overview
[diagrams/architecture.excalidraw](diagrams/architecture.excalidraw) is the hand-drawn overview for
newcomers. It shows two parts:
1. **The product.** A cricket question goes to the Q&A API. Stats questions use MCP tools over a
   stats database loaded from Cricsheet. Rules questions search a vector index of my own rule notes.
   Claude writes the answer with its sources.
2. **The platform.** A skill moves from incubator, through CI, to an eval gate scored against the
   eval set. A pass goes to the marketplace and a fail goes back to the incubator. The control tower
   shows usage, cost and quality to risk partners.

To edit it, open the file at https://excalidraw.com (menu, then Open). To update the image below,
export it as PNG with "Embed scene" ticked and save it as `diagrams/architecture.png`.

![Agent Factory architecture](diagrams/architecture.png)

## Detailed diagram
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

  subgraph App[First customer - cricket assistant]
    CS[Cricsheet JSON] --> LOAD[Match data loader] --> DB[(Stats database)]
    NOTES[My rule notes] --> ING[Chunking and embedding] --> VS[(Vector index)]
    API[Q and A API with citations] --> VS
    API --> MCP[MCP stats tools] --> DB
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

## Where to read more
| Doc | Covers |
|---|---|
| [03-software-design.md](03-software-design.md) | Layers, patterns, validation, request flow, test strategy |
| [04-ci-cd.md](04-ci-cd.md) | CI pipeline, supply-chain controls, planned CD |
| [05-observability.md](05-observability.md) | Planned (#15) |
| [06-deployment.md](06-deployment.md) | Planned (#12) |
| [interview-guide.md](interview-guide.md) | Talking points and likely questions per topic |
| [cricket-api README](../services/cricket-api/README.md#inside-the-service) | One service, file by file |

## Components

| Component | Responsibility | Status |
|---|---|---|
| Match data loader | Download Cricsheet JSON, load into the stats database | not started |
| Rules ingestion | Chunk and embed my rule notes | not started |
| MCP stats tools | Read-only queries over the stats database | not started |
| Q and A API | Route to stats tools or rules retrieval, answer, cite | skeleton done (#2), see [services/cricket-api](../services/cricket-api/README.md) |
| Eval harness | Datasets, runner, LLM judge, regression gate | not started |
| Release pipeline | Tests, security scans, eval gate, promotion | CI quality gate done (#22, [04-ci-cd.md](04-ci-cd.md)); scans, eval gate not started |
| Control tower | Adoption, quality, cost, SLO view | not started |
| Infra | Terraform, Kubernetes, Argo CD | not started |

## Cross-cutting concerns
- Security: secrets handling, least privilege, scanning, prompt-injection tests
- Observability: latency, token cost, error rate, eval score over time
- Governance: audit log of agent actions, human confirmation for risky steps
