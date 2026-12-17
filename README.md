# Agent Factory

A miniature internal AI enablement platform: a place where a regulated organisation's engineers can
publish, evaluate, release and monitor AI skills and assistants safely.

**Status:** Week 1 - foundations. See `docs/` for the vision, PRD, architecture and decision records.

## Why this project exists

It is a learning and portfolio project that covers every layer of an AI platform role:
product thinking, LLM application building, evals, cloud platform engineering, security
and governance, observability and cost, and developer enablement.

The demo product is cricket, so it is fun to use and easy to check. The platform around it
(eval gates, guardrails, audit logs, cost tracking) is built to the standard a regulated
organisation would expect.

## Repo map

| Path | What lives there |
|---|---|
| `docs/` | Vision, PRD, architecture, software design, CI/CD, ADRs (decision records), learning log, [interview guide](docs/interview-guide.md) |
| `services/` | Application code (first customer: a cricket stats and rules assistant, see ADR 0002) |
| `skills/` | Claude Code skills and plugins published through the factory |
| `evals/` | Eval datasets, runner and LLM-judge harness |
| `infra/` | Terraform, Kubernetes and GitOps config |

## Working rules

- Public data and my own work only. No employer code or data, ever.
- Every significant choice gets an ADR in `docs/adr/`.
- Every PR runs tests; later, evals too.

## Data and credits

- Match data from [Cricsheet](https://cricsheet.org), licensed under the
  [Open Data Commons Attribution License (ODC-By 1.0)](http://opendatacommons.org/licenses/by/1.0/).
- Cricket rules content is my own plain-language notes, citing Law numbers. The official
  [Laws of Cricket](https://lawsofcricket.lords.org/home) are © MCC and are not copied into this repo.
