"""App-level wiring tests (things not owned by a single router)."""

import tomllib
from pathlib import Path

from fastapi.testclient import TestClient

PYPROJECT = Path(__file__).parent.parent / "pyproject.toml"


def test_api_version_matches_pyproject(client: TestClient) -> None:
    # Read pyproject.toml directly, not package metadata, so this would catch a
    # hard-coded version creeping back into the app.
    expected = tomllib.loads(PYPROJECT.read_text())["project"]["version"]
    assert client.get("/openapi.json").json()["info"]["version"] == expected
