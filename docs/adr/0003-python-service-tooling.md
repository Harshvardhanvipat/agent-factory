# ADR 0003: Python service tooling and layout

- Status: accepted
- Date: 2026-12-02

## Context
`services/cricket-api` is the first Python service (#2). Later Python code (eval harness,
data loader) should follow the same pattern, so the choice of tooling and layout is made
once here. Needs: reproducible installs on laptop, CI and container; enforced type hints;
one command per quality check; nothing that needs explaining away in a review.

## Options considered
1. **pip + venv + requirements.txt**
   - Pros: built in, universally known.
   - Cons: no lockfile of the full dependency tree without extra tools (pip-tools); Python
     version managed separately (pyenv); slow.
2. **Poetry**
   - Pros: mature, lockfile, pyproject-based.
   - Cons: slower, own resolver quirks, does not manage the Python interpreter.
3. **uv (chosen)**
   - Pros: one tool for interpreter, virtualenv, dependency resolution and lockfile
     (`uv.lock`, like `package-lock.json` or `.terraform.lock.hcl`). Very fast, which matters
     in CI. Standard `pyproject.toml`, so leaving it later is cheap.
   - Cons: younger than pip/Poetry; one more tool to install.

Linting and types: **ruff** (replaces flake8, isort, black; includes bandit security rules)
and **mypy in strict mode** (type hints are only useful if something enforces them).
Tests: **pytest** with FastAPI's in-memory `TestClient`.

## Decision
- uv for environments and locking; `uv.lock` is committed.
- Python pinned to 3.13 (`requires-python` and `.python-version`). 3.14 exists, but 3.13
  is the safer target for the AI and embedding libraries coming in later tickets.
- `src/` layout: tests import the installed package, not the working folder, so packaging
  mistakes show up locally rather than in the container.
- Quality gate = `pytest`, `ruff check`, `ruff format --check`, `mypy --strict`. CI (#13)
  runs exactly these.
- Each service owns its `pyproject.toml` under `services/<name>/`.

## Consequences
- Easier: identical environments everywhere; CI is a thin wrapper over local commands.
- Harder: strict mypy adds friction with untyped third-party libraries (handle with
  targeted overrides, not by turning strict off).
- Revisit: if a shared Python library appears across services, consider a uv workspace.
