# ADR 0004: CI design - GitHub Actions, one workflow per service

- Status: accepted
- Date: 2026-12-17

## Context
PR #22 (the cricket-api skeleton) had tests, lint and type checks, but they only ran on my
laptop. "It passed locally" is not a merge gate. The repo is a monorepo that will hold
several services (cricket-api, an MCP server in TypeScript, an eval harness), so the CI
shape chosen now will be copied.

Constraints:
- CI must run exactly the commands a developer runs locally (ADR 0003), nothing extra.
- A change to one service should not run every other service's checks.
- The pipeline itself is an attack surface (supply chain), so it must follow least privilege.
- Free for a public repo.

## Options considered
1. **One workflow for the whole repo**
   - Pros: one file, simple to start.
   - Cons: every PR runs everything; Python and Node steps tangle together; a slow or flaky
     service blocks unrelated work.
2. **One workflow per service, `paths:` filter on the trigger**
   - Pros: each service owns its gate; a PR only runs what it touches; easiest YAML.
   - Cons: **incompatible with a required check.** A workflow skipped by a path filter
     never reports its check, so a PR that does not touch the service waits forever.
     (This was the first version; found when turning on branch protection.)
3. **One workflow per service, always triggered, job skipped by a `changes` job (chosen)**
   - Pros: same per-service ownership; the required check always reports (a job skipped
     by `if:` counts as passing); no third-party path-filter action needed (`git diff`).
   - Cons: a few seconds of runner time on unrelated PRs; slightly more YAML; the skip
     must fail safe (see Decision).
4. **Reusable workflow called by thin per-service workflows**
   - Pros: no duplication.
   - Cons: more indirection than one service justifies today.

CI system: **GitHub Actions**, because the code and PRs already live on GitHub and it needs
no extra infrastructure. Jenkins or GitLab CI would add a server or a migration for no gain.

## Decision
- `.github/workflows/cricket-api-ci.yml`, triggered on every PR and every push to `main`.
  A `changes` job diffs the change; the `check` job runs only if `services/cricket-api/**`
  or the workflow file changed.
- The skip fails safe: `check` also runs if the `changes` job fails, so a broken diff can
  never produce a green PR with nothing tested.
- `check` is a required status check on `main` (ruleset `protect-main`, pinned to the
  GitHub Actions app), with "branch must be up to date" on.
- Steps in `check`: `uv sync --locked`, `ruff check`, `ruff format --check`, `mypy src tests`, `pytest`.
- Hardening:
  - `permissions: contents: read` - the token cannot push, comment or publish.
  - Third-party actions pinned to a full commit SHA, with the version as a comment.
  - `persist-credentials: false` on checkout, so later steps cannot reuse the token.
  - `--locked` fails the build if `uv.lock` does not match `pyproject.toml`.
  - `concurrency` cancels superseded runs; `timeout-minutes: 10` stops hung jobs.
- pytest runs with `filterwarnings = ["error"]`: a new deprecation fails the build.
- Security scanning (SAST, dependency, container, secrets) is **not** in this workflow; it
  comes with #13.

## Consequences
- Easier: a red check on the PR means the change is not ready; reviewers stop re-running
  checks by hand.
- Easier: the next service copies this file and changes paths and commands.
- Harder: warnings-as-errors means a dependency upgrade can break the build with no code
  change. That is the point, but it costs time.
- Harder: SHA pins do not update themselves; they need Dependabot or Renovate (#13).
- Harder: "branch must be up to date" means clicking "Update branch" whenever `main` moves.
- Revisit: move to a reusable workflow when the third service arrives; then one required
  aggregate check is simpler than one per service.
