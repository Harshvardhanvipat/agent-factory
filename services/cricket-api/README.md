# cricket-api

The first customer of Agent Factory: a cricket stats and rules assistant (see
[ADR 0002](../../docs/adr/0002-choose-dataset.md)). Today it is a typed FastAPI skeleton
with health probes and CRUD for **rule notes** - my own plain-language notes on the Laws
of Cricket, which later get indexed for rules questions (#5, #6).

## Run it

Needs [uv](https://docs.astral.sh/uv/) (`brew install uv`). uv installs the pinned Python
(3.13) and the exact locked dependencies on first run.

```bash
cd services/cricket-api
uv run uvicorn cricket_api.main:create_app --factory --reload
```

Then open http://localhost:8000/docs for the interactive OpenAPI docs.

## Quality gate (what CI runs)

```bash
uv run pytest                                          # tests
uv run ruff check . && uv run ruff format --check .    # lint + formatting
uv run mypy src tests                                  # strict type checking
```

CI runs exactly these on every PR that touches this service:
[`.github/workflows/cricket-api-ci.yml`](../../.github/workflows/cricket-api-ci.yml),
explained in [docs/04-ci-cd.md](../../docs/04-ci-cd.md).

## Configuration

Environment variables, prefix `APP_`. No secrets in the repo.

| Variable | Default | Values |
|---|---|---|
| `APP_ENV` | `local` | `local`, `test`, `dev`, `prod` |

## API

| Method and path | Success | Errors |
|---|---|---|
| `GET /healthz` | 200 - liveness | |
| `GET /readyz` | 200 - readiness | (later: 503 when a dependency is down) |
| `POST /rule-notes` | 201 + `Location` header | 422 invalid input |
| `GET /rule-notes?law_number=&limit=&offset=` | 200 | 422 bad query |
| `GET /rule-notes/{id}` | 200 | 404, 422 bad id |
| `PATCH /rule-notes/{id}` | 200 | 404, 422 |
| `DELETE /rule-notes/{id}` | 204 | 404 |

## Inside the service

```mermaid
flowchart LR
  Client([HTTP client / tests])
  K8s([Kubernetes probes])

  subgraph svc[cricket-api]
    direction LR
    Main["main.py<br/>create_app()"]
    Cfg["config.py<br/>Settings from env vars"]

    subgraph HTTP[HTTP layer - routers/]
      Health["health.py<br/>/healthz /readyz"]
      Notes["rule_notes.py<br/>CRUD endpoints"]
    end

    Schemas["schemas.py<br/>Create / Update / Read models"]
    Repo{{"repository.py<br/>RuleNoteRepository (interface)"}}
    Mem[("InMemory<br/>implementation")]
    Future[("Real database<br/>later, #5")]
  end

  Client --> Notes
  K8s --> Health
  Main -- builds app, wires --> Health & Notes
  Cfg --> Main
  Notes -- validates with --> Schemas
  Notes -- "Depends()" --> Repo
  Repo --> Mem
  Repo -.-> Future
```

| File | Job | Why it is separate |
|---|---|---|
| `main.py` | `create_app()` builds and wires the app | Fresh app per test, no shared global state |
| `config.py` | Settings from environment variables | 12-factor config; secrets never in code |
| `schemas.py` | Input/output models and validation | Separate create/update/read models stop clients setting server-owned fields |
| `repository.py` | Storage interface + in-memory implementation | Swap storage without touching the HTTP layer |
| `routers/` | HTTP only: status codes, headers, 404s | Keeps web concerns out of storage and logic |

## Known limits (deliberate, for now)

- In-memory storage: data is lost on restart and not shared between replicas. A real store
  comes with the data ticket and its own ADR.
- No authentication: comes with guardrails (#11).
- No structured logging or metrics yet: comes with observability (#15).

## Credits

Match data (from #5 onwards) from [Cricsheet](https://cricsheet.org), licensed under ODC-By 1.0.
