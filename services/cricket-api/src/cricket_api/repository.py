"""Storage for rule notes, behind an interface (the repository pattern).

Routers depend on `RuleNoteRepository`, not on a concrete class. Swapping the
in-memory store for a real database later means adding one new class here;
the HTTP layer does not change.
"""

from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID, uuid4

from cricket_api.schemas import RuleNote, RuleNoteCreate, RuleNoteUpdate


class RuleNoteRepository(Protocol):
    """The interface. Any class with these methods qualifies (structural typing)."""

    def add(self, data: RuleNoteCreate) -> RuleNote: ...

    def get(self, note_id: UUID) -> RuleNote | None: ...

    def list(
        self, *, law_number: int | None = None, limit: int = 50, offset: int = 0
    ) -> list[RuleNote]: ...

    def update(self, note_id: UUID, data: RuleNoteUpdate) -> RuleNote | None: ...

    def delete(self, note_id: UUID) -> bool: ...


class InMemoryRuleNoteRepository:
    """Dict-backed store. Data is lost on restart and not shared between replicas -
    fine for a skeleton, replaced by a real database in a later ticket."""

    def __init__(self) -> None:
        self._notes: dict[UUID, RuleNote] = {}

    def add(self, data: RuleNoteCreate) -> RuleNote:
        now = datetime.now(UTC)
        note = RuleNote(id=uuid4(), created_at=now, updated_at=now, **data.model_dump())
        self._notes[note.id] = note
        return note

    def get(self, note_id: UUID) -> RuleNote | None:
        return self._notes.get(note_id)

    def list(
        self, *, law_number: int | None = None, limit: int = 50, offset: int = 0
    ) -> list[RuleNote]:
        notes = [
            n for n in self._notes.values() if law_number is None or n.law_number == law_number
        ]
        # Dicts keep insertion order, so this is oldest-first and stable across calls.
        return notes[offset : offset + limit]

    def update(self, note_id: UUID, data: RuleNoteUpdate) -> RuleNote | None:
        existing = self._notes.get(note_id)
        if existing is None:
            return None
        # exclude_unset: only fields the client actually sent. Without it, a PATCH
        # of {"title": "x"} would wipe every other field to None.
        changes = data.model_dump(exclude_unset=True)
        updated = existing.model_copy(update={**changes, "updated_at": datetime.now(UTC)})
        self._notes[note_id] = updated
        return updated

    def delete(self, note_id: UUID) -> bool:
        return self._notes.pop(note_id, None) is not None
