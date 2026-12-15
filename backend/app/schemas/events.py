"""Request/response models for events."""
from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, field_validator, model_validator

from app.models import Category
from app.schemas.common import Money, UtcDatetime


def _normalise_code(value: str) -> str:
    return value.strip().upper()


def _strip(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("must not be blank")
    return value


def _ensure_future(value: datetime) -> datetime:
    if value <= datetime.now(timezone.utc):
        raise ValueError("Event date and time must be in the future")
    return value


class EventCreate(BaseModel):
    event_code: str = Field(min_length=1, max_length=30)
    name: str = Field(min_length=1, max_length=150)
    venue: str = Field(min_length=1, max_length=150)
    category: Category
    description: str | None = Field(default=None, max_length=2000)
    starts_at: UtcDatetime
    ticket_price: Money
    seats_available: int = Field(ge=0)

    @field_validator("event_code")
    @classmethod
    def normalise_code(cls, value: str) -> str:
        return _strip(_normalise_code(value))

    @field_validator("name", "venue")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return _strip(value)

    @field_validator("starts_at")
    @classmethod
    def must_be_in_future(cls, value: datetime) -> datetime:
        return _ensure_future(value)


class EventUpdate(BaseModel):
    """Partial update: send only the fields that change.

    Seat counts are deliberately not editable here; use add-seats so that
    seats already sold can never be overwritten by mistake.
    """

    model_config = ConfigDict(extra="forbid")

    event_code: str | None = Field(default=None, min_length=1, max_length=30)
    name: str | None = Field(default=None, min_length=1, max_length=150)
    venue: str | None = Field(default=None, min_length=1, max_length=150)
    category: Category | None = None
    description: str | None = Field(default=None, max_length=2000)
    starts_at: UtcDatetime | None = None
    ticket_price: Money | None = None

    @field_validator("event_code")
    @classmethod
    def normalise_code(cls, value: str | None) -> str | None:
        return None if value is None else _strip(_normalise_code(value))

    @field_validator("name", "venue")
    @classmethod
    def strip_text(cls, value: str | None) -> str | None:
        return None if value is None else _strip(value)

    @field_validator("starts_at")
    @classmethod
    def must_be_in_future(cls, value: datetime | None) -> datetime | None:
        return None if value is None else _ensure_future(value)

    @model_validator(mode="after")
    def check_sent_fields(self):
        if not self.model_fields_set:
            raise ValueError("Provide at least one field to update")
        cleared = sorted(
            field for field in self.model_fields_set - {"description"} if getattr(self, field) is None
        )
        if cleared:
            raise ValueError(f"These fields cannot be empty: {', '.join(cleared)}")
        return self

    def changes(self) -> dict:
        """Only the fields the client actually sent."""
        return self.model_dump(exclude_unset=True)


class AddSeatsRequest(BaseModel):
    # StrictInt: rejects 2.5, "10" and true instead of silently coercing them.
    seats: StrictInt = Field(ge=1)


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: Category
    description: str | None
    starts_at: UtcDatetime
    ticket_price: Money
    seats_available: int


@dataclass(frozen=True)
class EventSearchFilters:
    """Optional search criteria; every criterion that is set must match."""

    name: str | None = None
    venue: str | None = None
    category: Category | None = None
    date_from: date | None = None
    date_to: date | None = None
    min_price: Decimal | None = None
    max_price: Decimal | None = None
