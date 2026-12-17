"""App factory: builds and wires the FastAPI application.

create_app() instead of a module-level global so every test gets a fresh app with
empty storage (no state leaking between tests), and so we can build the app with
different settings or dependencies per environment.
"""

from importlib.metadata import version

from fastapi import FastAPI

from cricket_api.config import Settings
from cricket_api.repository import InMemoryRuleNoteRepository, RuleNoteRepository
from cricket_api.routers import health, rule_notes


def create_app(
    settings: Settings | None = None,
    repository: RuleNoteRepository | None = None,
) -> FastAPI:
    settings = settings or Settings()

    app = FastAPI(
        title="Cricket API",
        # Single source of truth is pyproject.toml; read it from the installed package.
        version=version("cricket-api"),
        description=(
            "Cricket stats and rules assistant - first customer of Agent Factory. "
            "Match data from Cricsheet (cricsheet.org), licensed under ODC-By 1.0."
        ),
    )
    app.state.settings = settings
    app.state.rule_note_repository = repository or InMemoryRuleNoteRepository()

    app.include_router(health.router)
    app.include_router(rule_notes.router)
    return app
