"""CRUD endpoints for rule notes (my own plain-language notes on the Laws of Cricket)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status

from cricket_api.repository import RuleNoteRepository
from cricket_api.schemas import LawNumber, RuleNote, RuleNoteCreate, RuleNoteUpdate

router = APIRouter(prefix="/rule-notes", tags=["rule-notes"])


def get_repository(request: Request) -> RuleNoteRepository:
    """Dependency: hand the router whatever repository the app was built with.

    create_app() puts it on app.state; tests can override this function via
    app.dependency_overrides without touching router code.
    """
    repo: RuleNoteRepository = request.app.state.rule_note_repository
    return repo


Repo = Annotated[RuleNoteRepository, Depends(get_repository)]


def _not_found(note_id: UUID) -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, detail=f"Rule note {note_id} not found")


@router.post("", status_code=status.HTTP_201_CREATED)
def create_rule_note(data: RuleNoteCreate, repo: Repo, response: Response) -> RuleNote:
    note = repo.add(data)
    # REST convention: 201 Created says where the new resource lives.
    response.headers["Location"] = f"/rule-notes/{note.id}"
    return note


@router.get("")
def list_rule_notes(
    repo: Repo,
    law_number: Annotated[LawNumber | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[RuleNote]:
    return repo.list(law_number=law_number, limit=limit, offset=offset)


@router.get("/{note_id}")
def get_rule_note(note_id: UUID, repo: Repo) -> RuleNote:
    note = repo.get(note_id)
    if note is None:
        raise _not_found(note_id)
    return note


@router.patch("/{note_id}")
def update_rule_note(note_id: UUID, data: RuleNoteUpdate, repo: Repo) -> RuleNote:
    note = repo.update(note_id, data)
    if note is None:
        raise _not_found(note_id)
    return note


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rule_note(note_id: UUID, repo: Repo) -> None:
    if not repo.delete(note_id):
        raise _not_found(note_id)
