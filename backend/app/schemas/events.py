"""Request/response models for events."""
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import Category
from app.schemas.common import Money, UtcDatetime


def _normalise_code(value: str) -> str:
    return value.strip().upper()


def _strip(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("must not be blank")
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
        if value <= datetime.now(timezone.utc):
            raise ValueError("Event date and time must be in the future")
        return value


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
