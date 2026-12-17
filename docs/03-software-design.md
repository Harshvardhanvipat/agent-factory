# Software design

How the services are built inside, and why. This describes code that exists today;
anything marked **Planned** does not exist yet. For the system-level picture see
[02-architecture.md](02-architecture.md). For one service's file-by-file view see its README,
e.g. [cricket-api](../services/cricket-api/README.md#inside-the-service).

Status: cricket-api skeleton (#2). Updated 2026-12-17.

## 1. Layers

Each layer knows only about the layer below it. A request goes down; data comes back up.

```mermaid
flowchart TB
  HTTP["HTTP layer - routers/<br/>status codes, headers, 404s"]
  Contract["Contract - schemas.py<br/>what may come in, what goes out"]
  Store["Storage interface - repository.py<br/>RuleNoteRepository (Protocol)"]
  Impl[("Implementation<br/>InMemory today, database later (#5)")]
  Wiring["Wiring - main.py + config.py<br/>create_app(), Settings from env"]

  HTTP --> Contract
  HTTP --> Store
  Store --> Impl
  Wiring -. builds and injects .-> HTTP
  Wiring -. builds and injects .-> Store
```

| Rule | Why |
|---|---|
| Routers do HTTP only | Web concerns (status codes, headers) stay out of storage, so storage can be tested and swapped on its own |
| Routers depend on an interface, not a class | The in-memory store becomes a database by adding one class; no router changes |
| Wiring happens in one place (`create_app`) | Tests and environments build the app differently without patching globals |

## 2. Patterns used, and the problem each one solves

### App factory - `create_app()`
- **Problem:** a module-level `app = FastAPI()` is built once at import. Every test shares
  its state, so one test's data leaks into the next.
- **Solution:** a function that builds a fresh app. It takes optional `settings` and
  `repository` arguments, so a test can pass a fake.
- **Trade-off:** uvicorn needs `--factory` to call it. Small cost.

### Repository pattern with a `Protocol`
- **Problem:** if routers talk to a dict (or SQL) directly, changing storage means
  rewriting every endpoint.
- **Solution:** `RuleNoteRepository` is a `typing.Protocol` - an interface any class
  satisfies just by having the right methods (structural typing, checked by mypy).
- **Why Protocol, not an abstract base class:** implementations do not have to inherit
  from anything, and test fakes stay tiny.

### Dependency injection with `Depends()`
- `get_repository()` reads the repository from `app.state`. Routers declare
  `repo: Repo` and FastAPI supplies it per request.
- Tests can override it with `app.dependency_overrides` without touching router code.

### Separate create / update / read models (`schemas.py`)
- **Problem - mass assignment:** if one model is used for input and output, a client can
  send `id` or `created_at` and overwrite server-owned fields.
- **Solution:** `RuleNoteCreate` (what a client may send), `RuleNoteUpdate` (partial,
  all optional), `RuleNote` (what the server returns, including server fields).

### 12-factor config (`config.py`)
- Settings come from environment variables with the `APP_` prefix, via pydantic-settings.
- The same image runs on a laptop, in CI and in Kubernetes; only the environment changes.
- Secrets (the Claude API key, #3) will arrive the same way, never in the repo.
- Only settings that the code reads exist. An unused `log_level` was removed in review
  because setting it silently did nothing.

## 3. Validation: reject bad input at the edge

All input is validated by Pydantic before a router function runs. Bad input is a `422`
and never reaches storage.

| Rule | Where | Why |
|---|---|---|
| `extra="forbid"` | all input models | A typo like `lawnumber` is an error, not silently ignored |
| `str_strip_whitespace=True` | all input models | `"   "` becomes `""` and then fails `min_length` |
| `law_number` 1-42 | `LawNumber` type | The MCC Laws are numbered 1 to 42 |
| Title 1-200, body 1-10,000 chars | `Title`, `Body` | Bounded size: no empty values, no megabyte payloads |
| At most 20 tags, each 1-50 chars | `Tag`, `Tags` | Bounding the list alone still allowed 20 huge strings (found in review) |
| PATCH: omitted = keep, `null` = 422 | `RuleNoteUpdate` validator | `null` would erase a required field |
| `limit` 1-100, `offset` >= 0 | query params | No unbounded list responses |

**Partial update detail (PATCH).** `model_dump(exclude_unset=True)` returns only the fields
the client actually sent, so `{"title": "x"}` changes the title and nothing else. But
`exclude_unset` does not stop an explicit `{"title": null}`, so a `mode="before"`
validator rejects `None`.

## 4. API conventions

| Convention | Example |
|---|---|
| Plural resource nouns | `/rule-notes`, `/rule-notes/{id}` |
| `201 Created` + `Location` header on create | `Location: /rule-notes/<uuid>` |
| `204 No Content` on delete | empty body |
| `404` for an unknown id, `422` for a malformed one | `GET /rule-notes/not-a-uuid` is 422 |
| PATCH for partial update (no PUT) | Clients send only what changes |
| Offset pagination | `?limit=50&offset=0` |
| Response shape from the return type | FastAPI uses `-> RuleNote` as the response model |
| Version from package metadata | `pyproject.toml` is the single source of truth |

## 5. Request flow: `POST /rule-notes`

```mermaid
sequenceDiagram
  autonumber
  participant C as Client
  participant F as FastAPI
  participant S as RuleNoteCreate
  participant R as rule_notes router
  participant Repo as Repository

  C->>F: POST /rule-notes (JSON)
  F->>S: validate body
  alt invalid (bad law, extra field, too long)
    S-->>C: 422 with field errors
  else valid
    F->>R: create_rule_note(data, repo)
    Note over F,R: Depends(get_repository) supplies repo from app.state
    R->>Repo: add(data)
    Repo-->>R: RuleNote (id, created_at, updated_at set by server)
    R-->>C: 201 + Location header + RuleNote JSON
  end
```

## 6. Health probes

| Endpoint | Kubernetes probe | Question it answers | On failure |
|---|---|---|---|
| `/healthz` | liveness | Is the process alive? | Pod is restarted |
| `/readyz` | readiness | Can this pod take traffic now? | Pod is taken out of the Service, not restarted |

Liveness must **never** check dependencies: if the database blips, every pod would restart
at once and turn a small outage into a full one. Dependency checks go in `/readyz`
(**Planned** with #5 and #3).

## 7. Test strategy

- **Tool:** pytest with FastAPI's `TestClient`, which sends real HTTP requests to the app
  in memory (no server, no ports).
- **Isolation:** the `client` fixture builds a new app per test, so storage starts empty.
- **Level:** today these are API-level component tests - each test goes through routing,
  validation, the router and the in-memory store. That gives the most confidence per test
  for a small service.
- **Shape of the suite (27 tests):** happy paths, not-found, malformed ids, a parametrized
  table of invalid inputs, boundary tests (a 50-char tag passes, 51 fails), and a guard
  that the API version matches `pyproject.toml`.
- **Proving a test works:** for the tag limit, the new tests were run against the old
  schema first and failed (4 failures), then passed with the fix.
- **Warnings are errors:** `filterwarnings = ["error"]`.
- **Planned:** when a database implementation arrives, run one shared set of repository
  contract tests against both implementations, so the in-memory fake cannot drift from
  the real thing.

## 8. Known limits (deliberate, for now)

| Limit | Why it is acceptable now | Fixed by |
|---|---|---|
| In-memory storage: lost on restart, not shared between replicas | No data ticket yet | #5 |
| Update is read-modify-write; concurrent PATCHes can lose an update (sync endpoints run in a thread pool) | One user, local only | Database transactions, #5 |
| Empty PATCH `{}` still bumps `updated_at` | Arguable behaviour, harmless | Revisit with the database |
| List returns no total count | No client needs it yet | When the demo page (#21) needs paging |
| No authentication | Not deployed | #11 |
| No logging or metrics | Nothing to observe yet | #15 |
