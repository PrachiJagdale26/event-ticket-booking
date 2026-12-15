"""Use cases for managing and browsing events."""
from datetime import datetime, time, timedelta, timezone

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors import BusinessRuleError, ConflictError, NotFoundError
from app.models import Booking, BookingStatus, Event
from app.schemas.events import EventSearchFilters


def duplicate_code_message(code: str) -> str:
    return f"An event with code '{code}' already exists"


class EventService:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **fields) -> Event:
        self._ensure_code_is_free(fields["event_code"])
        event = Event(**fields)
        self.db.add(event)
        self._commit_or_conflict(fields["event_code"])
        self.db.refresh(event)
        return event

    def get(self, event_id: int) -> Event:
        event = self.db.get(Event, event_id)
        if event is None:
            raise NotFoundError("Event not found")
        return event

    def update(self, event_id: int, changes: dict) -> Event:
        event = self.get(event_id)
        if "event_code" in changes:
            self._ensure_code_is_free(changes["event_code"], ignore_event_id=event_id)
        for field, value in changes.items():
            setattr(event, field, value)
        self._commit_or_conflict(changes.get("event_code", event.event_code))
        self.db.refresh(event)
        return event

    def delete(self, event_id: int) -> None:
        event = self.get(event_id)
        has_confirmed = self.db.scalar(
            select(Booking.id).where(Booking.event_id == event_id, Booking.status == BookingStatus.CONFIRMED).limit(1)
        )
        if has_confirmed is not None:
            raise ConflictError("Cannot delete an event that has confirmed bookings")
        self.db.delete(event)
        self.db.commit()

    def add_seats(self, event_id: int, seats: int) -> Event:
        event = self.get(event_id)
        # Increment inside the database so a concurrent booking is never lost.
        self.db.execute(
            update(Event).where(Event.id == event_id).values(seats_available=Event.seats_available + seats)
        )
        self.db.commit()
        self.db.refresh(event)
        return event

    def list_upcoming(self) -> list[Event]:
        query = select(Event).where(Event.starts_at > datetime.now(timezone.utc)).order_by(Event.starts_at)
        return list(self.db.scalars(query))

    def search(self, filters: EventSearchFilters) -> list[Event]:
        self._validate_ranges(filters)
        query = select(Event).where(Event.starts_at > datetime.now(timezone.utc))

        if filters.name:
            query = query.where(Event.name.ilike(_contains(filters.name), escape="\\"))
        if filters.venue:
            query = query.where(Event.venue.ilike(_contains(filters.venue), escape="\\"))
        if filters.category:
            query = query.where(Event.category == filters.category)
        if filters.date_from:
            query = query.where(Event.starts_at >= _start_of_day(filters.date_from))
        if filters.date_to:
            # Inclusive: everything before midnight at the end of date_to.
            query = query.where(Event.starts_at < _start_of_day(filters.date_to) + timedelta(days=1))
        if filters.min_price is not None:
            query = query.where(Event.ticket_price >= filters.min_price)
        if filters.max_price is not None:
            query = query.where(Event.ticket_price <= filters.max_price)

        return list(self.db.scalars(query.order_by(Event.starts_at)))

    @staticmethod
    def _validate_ranges(filters: EventSearchFilters) -> None:
        if filters.min_price is not None and filters.max_price is not None and filters.min_price > filters.max_price:
            raise BusinessRuleError("min_price cannot be greater than max_price")
        if filters.date_from and filters.date_to and filters.date_from > filters.date_to:
            raise BusinessRuleError("date_from cannot be after date_to")

    def _ensure_code_is_free(self, code: str, ignore_event_id: int | None = None) -> None:
        query = select(Event.id).where(Event.event_code == code)
        if ignore_event_id is not None:
            query = query.where(Event.id != ignore_event_id)
        if self.db.scalar(query) is not None:
            raise ConflictError(duplicate_code_message(code))

    def _commit_or_conflict(self, code: str) -> None:
        # The unique index is the real guarantee; the pre-check above just
        # gives a friendly message in the common case.
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise ConflictError(duplicate_code_message(code))


def _contains(text: str) -> str:
    """LIKE pattern for a substring match, with LIKE wildcards in the input escaped."""
    escaped = text.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def _start_of_day(day) -> datetime:
    """Dates in search filters are calendar days in UTC."""
    return datetime.combine(day, time.min, tzinfo=timezone.utc)
