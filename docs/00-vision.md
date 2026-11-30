# Vision

## Problem
Engineering squads in a large regulated organisation want to use AI agents and skills,
but each squad builds its own, with no shared quality bar, no release process, no
visibility of cost or adoption, and no evidence for risk partners.

## Idea
Agent Factory is an internal platform that gives squads:
1. A **marketplace** of reviewed skills and plugins they can install.
2. An **incubator-to-marketplace release pipeline**: a skill is promoted only if it passes an eval gate.
3. A **control tower** showing adoption, quality, cost and incidents at a glance.
4. **Guardrails and evidence**: permissions, logging and audit trails a risk partner can trust.

## First customer product
A cricket assistant that answers two kinds of question (see ADR 0002):
- **Stats**, such as "Most Test wickets at Lord's since 2015?", answered by tool calls over
  Cricsheet ball-by-ball match data.
- **Rules**, such as "Is it out if a catch comes off the helmet?", answered from my own
  rule notes with Law-number citations.

It is the first "skill" released through the factory and the testbed for the eval harness.
The domain is cricket; the platform standards (evals, guardrails, audit, cost) are those of
a regulated organisation.

## Users
- Squad engineers (install and use skills)
- Platform engineers (build and run the factory) - that is me
- Risk and security partners (need evidence)

## Layers this project must cover
1. Product: users, PRD, metrics, roadmap
2. Application: RAG, agents, skills, MCP
3. Evals: datasets, judge, regression gates
4. Platform: IaC, containers, GitOps, CI/CD
5. Security and governance: guardrails, scanning, prompt-injection tests
6. Observability and cost: latency, tokens, SLOs
7. Enablement: docs, onboarding, communication
