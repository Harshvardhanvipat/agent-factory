# ADR 0002: Choose the first customer's dataset - cricket

- Status: accepted
- Date: 2026-11-30

## Context
Agent Factory needs a first customer product: a real assistant that goes through the
incubator, eval gate and marketplace. It is the testbed for the eval harness, so the
data behind it decides what we can build and test.

The original plan was a cited Q&A assistant over the Australian Information Security
Manual (ISM). It fits regulated-industry roles, but it is dry, and it only exercises
document retrieval (RAG). It gives the MCP and tool-use layer little to do.

Constraints:
- Public data only. Every source must have a licence that allows storing it, processing
  it and showing results in a public portfolio.
- Questions must have answers we can check, so evals can tell right from wrong.
- The data should exercise both retrieval over text and tool calls over structured data.
- I should enjoy the domain enough to work on it for 12 weeks.

## Options considered
1. **ISM (original plan)**
   - Pros: public government document, matches regulated-industry roles.
   - Cons: retrieval only, no structured data for tools, hard to stay motivated.
2. **Football: StatsBomb open data + IFAB Laws of the Game**
   - Pros: rich event data, wide appeal.
   - Cons: the open data covers selected competitions only. Licences not checked in
     detail; this option lost on the other points before that was needed.
3. **Cricket: Cricsheet data + the official MCC Laws text**
   - Pros: the Laws text is the authoritative source for rules questions.
   - Cons: not allowed. The lords.org Terms of Use (updated 29 January 2026) limit copying
     to "personal non-commercial use" (clause 5.4) and ban scraping or aggregating data
     from the site (clause 4.5(l)). No open licence is stated for the Laws text.
4. **Cricket: Cricsheet data + my own rule notes (chosen)**
   - Pros: Cricsheet is openly licensed and large (about 23,000 matches, ball by ball).
     Stats questions need real tool calls (queries), which gives MCP a real job. Rule
     notes written in my own words are my own work, so I can store and index them.
   - Cons: my rule notes may contain mistakes, so they need review and eval coverage.
     More work up front than downloading a document.

## Decision
The first customer product is a **cricket assistant** with two kinds of question:

| Kind | Source | Licence | Technique |
|---|---|---|---|
| Stats ("Most Test wickets at Lord's since 2015?") | Cricsheet JSON match data and people register | ODC-By 1.0 (CC BY 4.0 for the XML files, which we do not use) | Tool calls / MCP over a stats database |
| Rules ("Is it out if a catch comes off the helmet?") | My own plain-language rule notes, citing Law numbers | My own work | RAG with citations |

Rules:
- **Do not** copy, scrape or store the MCC Laws text. Rule notes cite Law numbers and
  link to lawsofcricket.lords.org for the official wording.
- **Credit Cricsheet** in the README and in the app's UI or API responses:
  "Match data from Cricsheet (cricsheet.org), licensed under ODC-By 1.0." Any dataset we
  derive from it and share must keep that licence notice.
- Download data with a script, not by committing raw zips. Record the download date so
  results can be reproduced.

Licence check done on 2026-11-30 from cricsheet.org/licensing and
lords.org/information/terms-of-use. This is a personal reading, not legal advice.

## Consequences
- Easier: evals. Stats answers can be checked exactly against the data. Rules answers
  can be checked against my notes.
- Easier: the MCP and tool-use milestone (M3) now has a real use case.
- Harder: writing and maintaining rule notes. Mistakes in them become mistakes in answers.
- Harder: the regulated-industry story now lives in the platform layer (eval gates,
  guardrails, audit logs, cost), not in the demo domain. The README must make that clear.
- Revisit: if Cricsheet's licence changes, or if MCC grants permission to use the Laws text.
- Known gap: Cricsheet currently withholds 388 matches involving Afghanistan.
- Follow-up: update README, vision and architecture, and rename board issues #5, #6, #7 and #9.
