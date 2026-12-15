"""Request/response models for bookings."""
from pydantic import BaseModel, ConfigDict, Field, StrictInt

from app.models import BookingStatus, Category
from app.schemas.common import Money, UtcDatetime


class BookTicketsRequest(BaseModel):
    # StrictInt: 2.5, "2" and true are rejected rather than silently coerced.
    tickets: StrictInt = Field(ge=1)


class BookedEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: Category
    starts_at: UtcDatetime


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tickets: int
    unit_price: Money
    total_price: Money
    status: BookingStatus
    booked_at: UtcDatetime
    cancelled_at: UtcDatetime | None
    can_cancel: bool
    event: BookedEventOut
