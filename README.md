# Agent Factory

A miniature internal AI enablement platform: a place where a regulated organisation's engineers can
publish, evaluate, release and monitor AI skills and assistants safely.

**Status:** Week 1 - foundations. See `docs/` for the vision, PRD, architecture and decision records.

## Why this project exists

It is a learning and portfolio project that covers every layer of an AI platform role:
product thinking, LLM application building, evals, cloud platform engineering, security
and governance, observability and cost, and developer enablement.

## Repo map

| Path | What lives there |
|---|---|
| `docs/` | Vision, PRD, architecture, ADRs (decision records), learning log |
| `services/` | Application code (first customer: a cited Q&A assistant over the public ISM) |
| `skills/` | Claude Code skills and plugins published through the factory |
| `evals/` | Eval datasets, runner and LLM-judge harness |
| `infra/` | Terraform, Kubernetes and GitOps config |

## Working rules

- Public data and my own work only. No employer code or data, ever.
- Every significant choice gets an ADR in `docs/adr/`.
- Every PR runs tests; later, evals too.
