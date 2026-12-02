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
