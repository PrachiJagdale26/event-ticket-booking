"""Use cases for booking and cancelling tickets.

Seat counts are changed with a single conditional UPDATE
("... SET seats = seats - n WHERE seats >= n"), so two people racing for
the last seats can never both succeed: the database decides atomically.
"""
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.errors import BusinessRuleError, ConflictError, NotFoundError, PermissionDeniedError
from app.models import Booking, BookingStatus, Event, User, utc_now


class BookingService:
    def __init__(self, db: Session):
        self.db = db

    def book(self, user: User, event_id: int, tickets: int) -> Booking:
        event = self.db.get(Event, event_id)
        if event is None:
            raise NotFoundError("Event not found")
        if event.has_started():
            raise BusinessRuleError("This event has already started")

        reserved = self.db.execute(
            update(Event)
            .where(Event.id == event_id, Event.seats_available >= tickets, Event.starts_at > utc_now())
            .values(seats_available=Event.seats_available - tickets)
            .returning(Event.ticket_price)
        ).first()

        if reserved is None:
            self.db.rollback()
            raise self._why_not_bookable(event_id)

        unit_price = reserved.ticket_price
        booking = Booking(
            user_id=user.id,
            event_id=event_id,
            tickets=tickets,
            unit_price=unit_price,
            total_price=unit_price * tickets,
            status=BookingStatus.CONFIRMED,
        )
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        return booking

    def list_for_user(self, user: User) -> list[Booking]:
        query = (
            select(Booking)
            .where(Booking.user_id == user.id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        )
        return list(self.db.scalars(query).unique())

    def cancel(self, user: User, booking_id: int) -> Booking:
        booking = self.db.get(Booking, booking_id)
        if booking is None:
            raise NotFoundError("Booking not found")
        if booking.user_id != user.id:
            raise PermissionDeniedError("You can only cancel your own bookings")
        if booking.status == BookingStatus.CANCELLED:
            raise ConflictError("This booking is already cancelled")
        if booking.event.has_started():
            raise BusinessRuleError("Bookings cannot be cancelled after the event has started")

        # Conditional on still being confirmed, so a double-click cannot
        # return the same tickets twice.
        changed = self.db.execute(
            update(Booking)
            .where(Booking.id == booking_id, Booking.status == BookingStatus.CONFIRMED)
            .values(status=BookingStatus.CANCELLED, cancelled_at=utc_now())
        ).rowcount
        if changed == 0:
            self.db.rollback()
            raise ConflictError("This booking is already cancelled")

        self.db.execute(
            update(Event)
            .where(Event.id == booking.event_id)
            .values(seats_available=Event.seats_available + booking.tickets)
        )
        self.db.commit()
        self.db.refresh(booking)
        return booking

    def _why_not_bookable(self, event_id: int) -> BusinessRuleError:
        """Explain a failed reservation using the event's current state."""
        event = self.db.get(Event, event_id)
        self.db.refresh(event)
        if event.has_started():
            return BusinessRuleError("This event has already started")
        if event.seats_available == 0:
            return BusinessRuleError("This event is sold out")
        seats = "seat" if event.seats_available == 1 else "seats"
        return BusinessRuleError(f"Only {event.seats_available} {seats} available")
