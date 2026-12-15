"""HTTP routes for booking tickets and managing one's own bookings."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas.bookings import BookingOut, BookTicketsRequest
from app.services.booking_service import BookingService

router = APIRouter(tags=["bookings"])


@router.post("/api/events/{event_id}/book", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def book_tickets(
    event_id: int,
    payload: BookTicketsRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return BookingService(db).book(user, event_id, payload.tickets)


@router.get("/api/bookings/me", response_model=list[BookingOut])
def my_bookings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return BookingService(db).list_for_user(user)


@router.post("/api/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(booking_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return BookingService(db).cancel(user, booking_id)
