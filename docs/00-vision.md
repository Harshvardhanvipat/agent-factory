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
A cited Q&A assistant over the public Australian Information Security Manual (ISM).
It is the first "skill" released through the factory and the testbed for the eval harness.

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
