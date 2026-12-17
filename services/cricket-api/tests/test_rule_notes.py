from typing import Any
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient


def _create(client: TestClient, payload: dict[str, Any]) -> dict[str, Any]:
    response = client.post("/rule-notes", json=payload)
    assert response.status_code == 201, response.text
    body: dict[str, Any] = response.json()
    return body


# ---------- happy paths ----------


def test_create_returns_201_with_location_and_server_fields(
    client: TestClient, note_payload: dict[str, Any]
) -> None:
    response = client.post("/rule-notes", json=note_payload)

    assert response.status_code == 201
    note = response.json()
    assert response.headers["location"] == f"/rule-notes/{note['id']}"
    assert note["title"] == note_payload["title"]
    assert note["created_at"] == note["updated_at"]


def test_get_returns_created_note(client: TestClient, note_payload: dict[str, Any]) -> None:
    created = _create(client, note_payload)

    response = client.get(f"/rule-notes/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_list_filters_by_law_number(client: TestClient, note_payload: dict[str, Any]) -> None:
    _create(client, note_payload)  # Law 33
    _create(client, {**note_payload, "law_number": 36, "title": "LBW basics"})

    all_notes = client.get("/rule-notes").json()
    law_36 = client.get("/rule-notes", params={"law_number": 36}).json()

    assert len(all_notes) == 2
    assert [n["title"] for n in law_36] == ["LBW basics"]


def test_list_paginates(client: TestClient, note_payload: dict[str, Any]) -> None:
    for i in range(3):
        _create(client, {**note_payload, "title": f"note {i}"})

    page = client.get("/rule-notes", params={"limit": 2, "offset": 1}).json()

    assert [n["title"] for n in page] == ["note 1", "note 2"]


def test_patch_changes_only_sent_fields(client: TestClient, note_payload: dict[str, Any]) -> None:
    created = _create(client, note_payload)

    response = client.patch(f"/rule-notes/{created['id']}", json={"title": "New title"})

    assert response.status_code == 200
    updated = response.json()
    assert updated["title"] == "New title"
    assert updated["body"] == created["body"]  # untouched
    assert updated["created_at"] == created["created_at"]
    assert updated["updated_at"] > created["updated_at"]  # ISO-8601 strings sort by time


def test_delete_then_get_returns_404(client: TestClient, note_payload: dict[str, Any]) -> None:
    created = _create(client, note_payload)

    assert client.delete(f"/rule-notes/{created['id']}").status_code == 204
    assert client.get(f"/rule-notes/{created['id']}").status_code == 404


# ---------- not found ----------


@pytest.mark.parametrize(
    ("method", "body"),
    [("get", None), ("patch", {"title": "x"}), ("delete", None)],
)
def test_unknown_id_returns_404(
    client: TestClient, method: str, body: dict[str, Any] | None
) -> None:
    url = f"/rule-notes/{uuid4()}"
    response = client.request(method.upper(), url, json=body)
    assert response.status_code == 404


def test_malformed_id_returns_422(client: TestClient) -> None:
    assert client.get("/rule-notes/not-a-uuid").status_code == 422


# ---------- validation ----------


@pytest.mark.parametrize(
    "override",
    [
        {"law_number": 0},  # Laws start at 1
        {"law_number": 43},  # and end at 42
        {"title": ""},  # empty
        {"title": "   "},  # whitespace only (stripped to empty)
        {"id": "00000000-0000-0000-0000-000000000000"},  # server-owned field
        {"unexpected": "field"},  # typo protection
        {"tags": [""]},  # empty tag
        {"tags": ["   "]},  # whitespace-only tag (stripped to empty)
        {"tags": ["x" * 51]},  # tag over 50 characters
        {"tags": [f"t{i}" for i in range(21)]},  # more than 20 tags
    ],
)
def test_create_rejects_invalid_input(
    client: TestClient, note_payload: dict[str, Any], override: dict[str, Any]
) -> None:
    response = client.post("/rule-notes", json={**note_payload, **override})
    assert response.status_code == 422


def test_create_rejects_missing_required_field(
    client: TestClient, note_payload: dict[str, Any]
) -> None:
    del note_payload["body"]
    assert client.post("/rule-notes", json=note_payload).status_code == 422


def test_patch_rejects_explicit_null(client: TestClient, note_payload: dict[str, Any]) -> None:
    created = _create(client, note_payload)

    response = client.patch(f"/rule-notes/{created['id']}", json={"title": None})

    assert response.status_code == 422
    assert client.get(f"/rule-notes/{created['id']}").json()["title"] == note_payload["title"]


def test_create_accepts_tag_at_max_length(client: TestClient, note_payload: dict[str, Any]) -> None:
    # Boundary: 50 characters is allowed, 51 is not (see the invalid cases above).
    note = _create(client, {**note_payload, "tags": ["x" * 50]})
    assert note["tags"] == ["x" * 50]


def test_patch_rejects_invalid_tag(client: TestClient, note_payload: dict[str, Any]) -> None:
    # RuleNoteUpdate reuses the same Tags type, so PATCH must enforce the limit too.
    created = _create(client, note_payload)
    response = client.patch(f"/rule-notes/{created['id']}", json={"tags": ["x" * 51]})
    assert response.status_code == 422
