"""API contract: the shapes of data going in and out.

Three models instead of one, so a client can never set server-owned fields
(id, created_at, updated_at). That bug class is called "mass assignment".
"""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

# The MCC Laws of Cricket are numbered 1 to 42.
LawNumber = Annotated[int, Field(ge=1, le=42, description="MCC Law number, 1-42")]
Title = Annotated[str, Field(min_length=1, max_length=200)]
Body = Annotated[str, Field(min_length=1, max_length=10_000)]
# Bound each tag as well as the list: otherwise 20 tags of 1 MB each pass validation.
Tag = Annotated[str, Field(min_length=1, max_length=50)]
Tags = Annotated[list[Tag], Field(max_length=20)]


class _StrictModel(BaseModel):
    # extra="forbid": unknown fields are a 422 error, not silently dropped.
    # Catches client typos like "lawnumber" early.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class RuleNoteCreate(_StrictModel):
    """What a client sends to create a note."""

    law_number: LawNumber
    title: Title
    body: Body
    tags: Tags = []


class RuleNoteUpdate(_StrictModel):
    """Partial update (PATCH): every field optional; only sent fields change."""

    law_number: LawNumber | None = None
    title: Title | None = None
    body: Body | None = None
    tags: Tags | None = None

    # "Field not sent" means "leave it alone". "Field sent as null" would erase a
    # required value, so reject it. Validators only run on fields actually sent.
    @field_validator("*", mode="before")
    @classmethod
    def _reject_explicit_null(cls, value: object) -> object:
        if value is None:
            raise ValueError("may be omitted but not null")
        return value


class RuleNote(BaseModel):
    """What the server returns: the stored note including server-owned fields."""

    id: UUID
    law_number: int
    title: str
    body: str
    tags: list[str]
    created_at: datetime
    updated_at: datetime
