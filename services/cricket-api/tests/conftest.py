"""Shared pytest fixtures. A fixture is setup code pytest injects by argument name."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from cricket_api.config import Settings
from cricket_api.main import create_app


@pytest.fixture
def client() -> Iterator[TestClient]:
    """A brand-new app (and so empty storage) for every test.

    TestClient sends real HTTP requests to the app in memory - no server, no ports.
    """
    app = create_app(settings=Settings(env="test"))
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def note_payload() -> dict[str, object]:
    return {
        "law_number": 33,
        "title": "Catch off the helmet",
        "body": "A catch that rebounds off a fielder's helmet can still be completed.",
        "tags": ["dismissals"],
    }
