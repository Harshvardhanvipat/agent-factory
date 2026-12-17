# Learning log

One entry per week: what I built, what failed, what I measured, what I would change.

## Week 1
- Chose cricket as the first customer (ADR 0002) after a licence check ruled out copying the MCC Laws text.
- Built the cricket-api skeleton (#2): FastAPI app factory, Pydantic schemas, repository
  interface with an in-memory store, liveness/readiness probes, 20 tests, ruff + strict mypy.
  Tooling choice recorded in ADR 0003 (uv).
- Learned: `exclude_unset` makes PATCH safe for omitted fields, but an explicit `null` still
  gets through - needed a validator to reject it, plus a test that guards it.
- Would change: nothing yet; in-memory storage is a known, deliberate gap until the data ticket.

## Week 3
- Closed out #2 (PR #22) after a self-review: switched the test client to `httpx2`, made
  pytest fail on any warning, removed an unused `APP_LOG_LEVEL` setting, read the API
  version from package metadata, and bounded each tag to 1-50 characters.
- Added the first CI workflow (ADR 0004): lint, format, strict types and tests on every PR
  that touches the service. Read-only token, SHA-pinned actions, `uv sync --locked`.
  Green on its first run in about 15 seconds.
- Learned: check a new dependency's provenance *before* adding it. `httpx2` looked like a
  typosquat; PyPI's trusted-publishing attestation tied the wheel to `pydantic/httpx2`'s
  release workflow, and the `uv.lock` hash matched PyPI.
- Learned: prove a test can fail. The new tag tests failed 4 times against the old schema
  before passing with the fix.
- Measured: 20 to 27 tests, still under 0.2 s locally.
- Would change: put CI in the first PR of a service, not after it. Docs drifted the moment
  CI existed (the architecture status table), so docs updates are now a PR checklist item.
- Protected `main` with a ruleset (`protect-main`): PR required, CI `check` required and up
  to date, no force push or deletion, no bypass.
- Learned: a required check plus a `paths:` filter deadlocks docs-only PRs - the skipped
  workflow never reports. Fixed by always running the workflow and skipping the job with
  `if:` (skipped jobs count as passing), with a fail-safe so a broken diff runs the checks.
- Wrote the engineering docs: software design, CI/CD, placeholders for observability and
  deployment, and an interview guide.
