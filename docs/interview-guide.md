# Interview guide

My study notes for talking about this project. Each topic has a short pitch, the decisions
and their trade-offs, what a senior engineer would criticise, and questions I should be
ready for, with my answers. Every claim here points at real code or a real doc, so I can
open it and show it.

**How to use it:** read the 30-second pitch aloud until it is natural. For each topic, cover
the answer column and answer the questions out loud. When a ticket ships, add to its topic.

Last updated 2026-12-17 (after #2: cricket-api skeleton, CI, docs).

---

## 0. The project in 30 seconds

> Agent Factory is a miniature internal AI enablement platform - the kind a regulated
> organisation needs so squads can publish, evaluate, release and monitor AI skills safely.
> Its first customer is a cricket assistant: stats questions answered by tool calls over
> open Cricsheet data, rules questions answered from my own notes with citations. The demo
> domain is fun on purpose; the platform around it - eval gates, guardrails, audit, cost
> tracking - is built to a regulated standard. I record every significant decision as an
> ADR, and every layer is documented so I can defend it.

**What is built today:** a typed FastAPI service with CRUD for rule notes, 27 tests, strict
type checking and a CI gate. **What is not:** the AI parts, evals, deployment, observability.
Be upfront about that; it is a 12-week build and I am partway through.

---

## 1. Decision making and documentation

**Pitch:** decisions are written down before or as they are made, as ADRs - context,
options, decision, consequences. There are four so far. Docs describe what is built and
mark anything planned as Planned.

| Evidence | Where |
|---|---|
| ADR process | [ADR 0001](adr/0001-record-architecture-decisions.md) |
| Licence-driven domain choice | [ADR 0002](adr/0002-choose-dataset.md) |
| Tooling choice | [ADR 0003](adr/0003-python-service-tooling.md) |
| CI design | [ADR 0004](adr/0004-ci-design.md) |

**Questions**
- *Why ADRs and not a wiki?* - They live next to the code, are reviewed in PRs, and are
  never edited after acceptance - a new ADR supersedes an old one. So the history of *why*
  survives, which a wiki page that keeps being rewritten loses.
- *Tell me about a decision you reversed.* - The first customer was going to be the
  Australian ISM (security manual). I switched to cricket (ADR 0002): ISM only exercised
  retrieval, not tool calls, so the MCP layer would have had nothing real to do. And the
  licence check changed the design: the MCC Laws text cannot be copied (lords.org terms,
  clauses 5.4 and 4.5(l)), so rules answers come from my own notes and cite Law numbers.
- *How do you handle data licensing?* - Checked before building, recorded in the ADR with
  the date and the clauses, attribution in README and API description. Raw data is
  downloaded by script, not committed.

---

## 2. Software design

**Pitch:** a layered service - HTTP, contract, storage interface, implementation - wired
in one place. Each pattern exists to solve a specific problem I can name. Details:
[03-software-design.md](03-software-design.md).

| Decision | Problem it solves | Trade-off |
|---|---|---|
| App factory `create_app()` | Shared global app leaks state between tests | uvicorn needs `--factory` |
| Repository behind a `Protocol` | Storage change would touch every endpoint | One more indirection |
| `Depends()` injection | Routers hard-coding their storage | Slight framework magic |
| Separate create/update/read models | Mass assignment (client sets `id`, `created_at`) | Three models instead of one |
| Env-var settings with `APP_` prefix | Config and secrets in code; per-env builds | Must document every variable |
| Version read from package metadata | Two copies of the version drifting | Needs the package installed (it always is with uv) |

**What a senior engineer would criticise (and my answer)**
- *"The in-memory update is a read-modify-write - concurrent PATCHes lose updates."* -
  Correct. FastAPI runs sync endpoints in a thread pool, so it is a real race. It is a
  known, documented limit; the database in #5 fixes it with transactions. I would not add a
  lock to a store I am about to delete.
- *"The repository has a method called `list`, shadowing the builtin."* - Only inside the
  class body, and nothing later in the class uses the builtin; mypy strict passes. It
  reads naturally (`repo.list()`). If it ever caused a bug, I would rename it `list_notes`.
- *"You are not testing the repository in isolation."* - True. API-level tests give more
  confidence per test today. When the database arrives, I plan shared contract tests
  run against both implementations.

**Questions**
- *Why a Protocol and not an ABC?* - Structural typing: anything with the right methods
  qualifies, checked by mypy. Fakes do not need to inherit. An ABC also adds a runtime
  check I do not need.
- *Liveness vs readiness?* - Liveness: is the process alive; failure restarts the pod. It
  must never check dependencies, or a database blip restarts every pod at once. Readiness:
  can it take traffic; failure removes it from the Service without restarting it.

---

## 3. API design and validation

**Pitch:** reject bad input at the edge. Everything is validated by Pydantic before my
code runs, and every field is bounded.

- `201` + `Location`, `204` on delete, `404` unknown id vs `422` malformed id.
- `extra="forbid"`, whitespace stripping, bounded lengths, `law_number` 1-42, at most 20
  tags of 1-50 characters, `limit` at most 100.
- PATCH: `exclude_unset` keeps omitted fields; a validator rejects explicit `null`.

**Questions**
- *How does your PATCH work, and what is the catch?* - `model_dump(exclude_unset=True)`
  returns only fields the client sent, so a partial update cannot wipe other fields. The
  catch: an explicit `null` is "set", so it would erase a required field. A `mode="before"`
  validator rejects it, and a test guards it.
- *Why bound every field?* - Unbounded input is a cheap denial of service and a storage
  problem. Example from my own review: the tag *list* was capped at 20, but each tag was
  unbounded - 20 one-megabyte strings passed. Now each tag is 1-50 characters.
- *Why PATCH and not PUT?* - Clients only send what changes; PUT would force them to send
  the whole object and race with other writers more.

---

## 4. Testing

**Pitch:** 27 tests, each on a fresh app, run in under a second. Warnings fail the build.

- Fixtures in `conftest.py` build a new app per test, so storage starts empty.
- Parametrized table of invalid inputs; boundary tests (50 chars passes, 51 fails).
- A guard test: the OpenAPI version must equal `pyproject.toml`, read directly with `tomllib`.

**Questions**
- *How do you know a test actually tests something?* - Run it against the code without
  the fix and watch it fail. For the tag limit: 4 failures on the old schema, all pass with
  the fix.
- *Why `filterwarnings = ["error"]`?* - Deprecation warnings are future breakages. If they
  only print, nobody reads them. Failing the build makes them get fixed when they appear,
  while the fix is small. Cost: an upgrade can break the build with no code change.

---

## 5. Tooling

**Pitch:** uv for Python and dependencies, ruff for lint and format, mypy strict, pytest.
[ADR 0003](adr/0003-python-service-tooling.md).

**Questions**
- *Why uv over Poetry or pip?* - One tool for the interpreter, virtualenv and lockfile;
  very fast in CI; standard `pyproject.toml`, so leaving it is cheap. Cons: younger.
- *Why mypy strict?* - Type hints are only useful if something enforces them. Friction
  with untyped libraries is handled with targeted overrides, not by turning strict off.
- *Why the `src/` layout?* - Tests import the installed package, not the working folder,
  so packaging mistakes show up locally instead of in the container.

---

## 6. CI/CD and supply chain

**Pitch:** CI runs exactly the local commands on every PR that touches the service, with a
read-only token and SHA-pinned actions. CD is planned. Details:
[04-ci-cd.md](04-ci-cd.md), [ADR 0004](adr/0004-ci-design.md).

**What a senior engineer would criticise (and my answer)**
- *"Your skip logic could fail open."* - If the `changes` job fails, `check` would be
  skipped, and skipped counts as passing. So `check` also runs when `changes` fails, not
  only when it finds changes. When in doubt, test.
- *"No security scanning."* - Deliberately split into #13 so this PR stayed reviewable.
  GitGuardian already covers secrets on PRs.
- *"SHA pins go stale."* - Yes; Dependabot or Renovate in #13 will raise update PRs.

**Questions**
- *Why pin actions to SHAs?* - A tag is a movable pointer. In the 2025
  `tj-actions/changed-files` incident, tags were repointed to malicious code that dumped
  CI secrets. A SHA cannot be moved.
- *What does `permissions: contents: read` buy you?* - Least privilege. If any step is
  compromised, the token cannot push code, approve PRs or publish packages.
- *Why `uv sync --locked`?* - CI fails if the lockfile does not match `pyproject.toml`, so
  CI tests exactly the versions that were reviewed, with hashes.
- *How do you vet a new dependency?* - Example: `httpx2`. It looks like a typosquat of
  `httpx`. I checked that Starlette itself depends on it, that PyPI links it to the
  Pydantic org's repo, that the wheel has a trusted-publishing attestation from that repo's
  `publish.yml`, and that the hash in `uv.lock` matches PyPI.
- *Why one workflow per service?* - A PR only runs what it touches, and each service owns
  its gate. I accept some duplicated YAML and will move to a reusable workflow at the
  third service.
- *How is `main` protected?* - A repository ruleset, `protect-main`: PR required, the CI
  `check` must pass and the branch must be up to date, no force pushes, no deletion, no
  bypass - it applies to me too. 0 required approvals because I am the only developer and
  GitHub will not let you approve your own PR; in a team I would require 1 plus CODEOWNERS.
- *Rulesets or classic branch protection?* - Rulesets: the newer model, several can layer
  on one branch, readable by anyone with read access, and an "Evaluate" mode shows what a
  rule would block before enforcing it.
- *What goes wrong with required checks in a monorepo?* - If the workflow has a `paths:`
  filter, a PR that does not touch those paths never gets the check, and it waits forever
  on "Expected". Skip the job with `if:` instead of skipping the workflow; a skipped job
  counts as passing.
- *Why pin the required check to the GitHub Actions app?* - The rule matches on the check
  name. Without the app pinned, any integration - or anyone with write access calling the
  statuses API - could post a green status called `check`.
- *What is script injection in GitHub Actions?* - `${{ }}` expressions are pasted into
  the shell script before it runs, so a PR title or branch name containing shell code
  becomes code. Pass event values through `env:` and quote them as shell variables.

---

## 7. Planned topics (fill in as they ship)

| Topic | Ticket | Doc |
|---|---|---|
| Calling Claude with structured output | #3 | add to this guide |
| Data ingestion (Cricsheet) and storage choice | #5 | ADR + 03-software-design |
| Q&A: tool calls for stats, RAG with citations for rules | #6 | 03-software-design |
| MCP server | #9 | new service README |
| Evals and LLM judge, eval-gated promotion | #7, #8, #14 | new eval doc |
| Guardrails and prompt-injection testing | #11, #17 | new security doc |
| Deployment: Terraform, Kubernetes, Argo CD | #12 | [06-deployment.md](06-deployment.md) |
| Observability and cost | #15 | [05-observability.md](05-observability.md) |

---

## 8. "What would you do differently?"

- I wired up CI after writing the service, not before. Next service: CI in the first PR.
- I added the `httpx2` dependency before running my own provenance check, and caught it
  while writing the PR description. The habit now: vet first, then add.
- The architecture doc's status table went stale as soon as CI existed. Docs updates are
  now a PR checklist item.
