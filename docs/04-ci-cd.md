# CI/CD

How a change gets from a branch to `main`, and later to a running cluster. This describes
what exists today; anything marked **Planned** does not exist yet. The design choices are
recorded in [ADR 0004](adr/0004-ci-design.md).

Status: CI quality gate for cricket-api (PR #22). No CD yet. Updated 2026-12-17.

## 1. The pipeline today and where it is going

```mermaid
flowchart LR
  Dev[Branch + commits] --> PR[Pull request]

  subgraph CI["CI - built"]
    direction TB
    Sync["uv sync --locked"] --> Lint["ruff check"] --> Fmt["ruff format --check"] --> Types["mypy (strict)"] --> Tests["pytest<br/>warnings = errors"]
  end

  subgraph Sec["Security - Planned #13"]
    direction TB
    SAST[SAST] --> SCA[Dependency scan] --> Secrets[Secrets scan] --> Img[Container scan]
  end

  subgraph Eval["Eval gate - Planned #14"]
    EG[Eval set scored by LLM judge]
  end

  subgraph CD["CD - Planned #12"]
    direction TB
    Build[Build + push image] --> GitOps[Update manifests] --> Argo[Argo CD syncs to Kubernetes]
  end

  PR --> CI --> Sec --> Eval --> Review[Human review] --> Main[Merge to main] --> CD
  GG["GitGuardian (GitHub app)<br/>secret detection - built"] -.-> PR
```

## 2. The CI workflow, step by step

File: [`.github/workflows/cricket-api-ci.yml`](../.github/workflows/cricket-api-ci.yml)

Two jobs:

| Job | What it does |
|---|---|
| `changes` (~3 s) | `git diff --name-only base...head`; outputs `api=true` if `services/cricket-api/**` or the workflow file changed |
| `check` (~15 s) | Runs the steps below, only when `changes` says `api=true`. This is the **required** check on `main` |

Steps in `check`:

| Step | Command | What it catches |
|---|---|---|
| Install | `uv sync --locked` | `uv.lock` out of date with `pyproject.toml`; CI installs exactly the reviewed versions |
| Lint | `ruff check .` | Bugs (pyflakes, bugbear), insecure patterns (bandit `S` rules), unsorted imports, old syntax |
| Format | `ruff format --check .` | Unformatted code; formatting is never discussed in review |
| Types | `mypy src tests` (strict) | Missing or wrong type hints, `None` handling bugs |
| Tests | `pytest` | Behaviour regressions; any warning fails the run |

CI runs **the same commands** a developer runs locally (see the service README). If CI is
red, the same command reproduces it on a laptop.

### Triggers: why there is no `paths:` filter
- The workflow runs on **every** `pull_request` and every `push` to `main`.
- It used to have a `paths:` filter. But `check` is a required status check, and when a
  path filter skips a whole workflow, the check **never reports**. GitHub shows it as
  "Expected - Waiting for status" forever, and a docs-only PR can never merge.
- The fix is the standard monorepo pattern: skip the **job**, not the workflow. A job
  skipped by an `if:` condition reports as passing, so the required check is satisfied.
- **Fail safe:** `check` runs if `changes` succeeded and found changes, **or if `changes`
  failed**. Without that, a broken diff step would skip `check`, which counts as passing -
  a fail-open hole where nothing is tested but the PR goes green.
- The base and head SHAs reach the script through `env:`, not `${{ }}` inside `run:`, so
  nothing from the event is pasted into shell code (GitHub Actions script injection).

### Speed
- A docs-only PR costs one ~3 s `changes` job; `check` is skipped.
- `setup-uv` caches packages keyed on `uv.lock`. A warm run takes about 15 seconds.
- `concurrency` cancels an older run when a new commit is pushed to the same branch.

## 3. Pipeline security (supply chain)

The pipeline can read code and, later, push images and deploy. That makes it a target.

| Control | Where | Threat it addresses |
|---|---|---|
| `permissions: contents: read` | workflow | A compromised step cannot push code, open PRs or publish |
| Actions pinned to a full commit SHA | `uses: ...@<sha> # vX.Y.Z` | A tag can be moved to malicious code; a SHA cannot (see the 2025 `tj-actions/changed-files` incident) |
| `persist-credentials: false` | checkout | The token is not left in `.git/config` for later steps |
| `uv sync --locked` + committed `uv.lock` with hashes | install | A dependency silently resolving to a newer, possibly compromised version |
| Provenance check before adding a dependency | review habit | Typosquatted or hijacked packages |
| `timeout-minutes: 10` | job | A hung or abused job burning runner time |
| GitGuardian | GitHub app on PRs | A secret committed by mistake |

### Worked example: adding `httpx2`
Starlette deprecated `httpx` for its `TestClient` in favour of `httpx2`. A package with a
`2` on the end of a popular name is exactly what a typosquatter would publish, so before
trusting it:
1. Starlette's own package metadata lists `httpx2` as its test-client dependency.
2. PyPI links it to `github.com/pydantic/httpx2`, a repo owned by the Pydantic org.
3. The wheel has a **PyPI trusted-publishing attestation**: it was built and uploaded by
   that repo's `publish.yml` workflow, not by someone's laptop.
4. The SHA-256 hash in `uv.lock` matches the wheel on PyPI.

## 4. Merge policy: the `protect-main` ruleset

`main` is protected by a repository **ruleset** named `protect-main` (Settings → Rules →
Rulesets), created 2026-12-17. Rulesets are GitHub's newer replacement for classic branch
protection: several can apply at once, they can be viewed by anyone with read access, and
they can be set to "Evaluate" mode to test a rule before enforcing it.

| Rule | Setting | Why |
|---|---|---|
| Target | default branch (`~DEFAULT_BRANCH`) | Follows `main` even if it is renamed |
| Require a pull request | 0 approvals | Every change goes through a PR and CI. 0 approvals because I am the only developer and GitHub does not let you approve your own PR |
| Require conversation resolution | on | Every review comment thread must be resolved before merge, so feedback cannot be silently ignored |
| Require status checks | `check`, from the GitHub Actions app only | Pinning the source app (`integration_id` 15368) stops any other app or a manually posted status called `check` from satisfying it |
| Require branch up to date | on (strict) | The PR is tested against the latest `main`, not a stale one. Cost: click "Update branch" when `main` moves |
| Block force pushes | on | History on `main` cannot be rewritten |
| Block deletion | on | `main` cannot be deleted |
| Bypass list | empty | Applies to me too. In an emergency, I would edit the ruleset - which is itself logged |

How it was created (from the terminal; the same thing can be clicked in the UI):

```bash
gh api -X POST repos/{owner}/{repo}/rulesets --input ruleset.json
gh api repos/{owner}/{repo}/rules/branches/main     # verify what applies to main
```

Note: **Settings → Branches** (classic branch protection) shows nothing for `main`, and
`GET /branches/main/protection` returns "Branch not protected". Both only report classic
rules. Rulesets are under **Settings → Rules → Rulesets**. Do not add a classic rule as
well: two sources of truth for the same policy drift apart.

Repository setting: **Automatically delete head branches** is on. GitHub deletes a PR's
branch when it merges, and re-targets any PR stacked on it to `main`.

Other habits:
- Every change uses [the PR template](../.github/pull_request_template.md).
- Commits are small and single-purpose (fix, refactor, ci, docs), so each one can be
  explained and reverted on its own.

## 5. Planned stages

| Stage | Ticket | What it will add |
|---|---|---|
| Security scanning | #13 | SAST, dependency vulnerability scan, container image scan, Dependabot/Renovate for SHA pins |
| Eval gate | #14 | A skill is promoted from incubator to marketplace only if its eval score passes |
| Build and deploy | #12 | Container image, Terraform for infrastructure, Argo CD GitOps deploy to Kubernetes |

## 6. Known gaps
- GitGuardian runs on PRs but is not a *required* check yet.
- Pins do not update automatically until Dependabot or Renovate is added (#13).
- One workflow per service duplicates YAML; move to a reusable workflow at the third service.
