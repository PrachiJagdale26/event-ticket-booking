"""HTTP routes for /api/events."""
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user, require_admin
from app.models import Category
from app.schemas.events import AddSeatsRequest, EventCreate, EventOut, EventSearchFilters, EventUpdate
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_admin)])
def create_event(payload: EventCreate, db: Session = Depends(get_db)):
    return EventService(db).create(**payload.model_dump())


@router.get("", response_model=list[EventOut], dependencies=[Depends(get_current_user)])
def list_upcoming_events(db: Session = Depends(get_db)):
    return EventService(db).list_upcoming()


# Declared before "/{event_id}" so "search" is never mistaken for an id.
@router.get("/search", response_model=list[EventOut], dependencies=[Depends(get_current_user)])
def search_events(
    name: str | None = Query(default=None, max_length=150),
    venue: str | None = Query(default=None, max_length=150),
    category: Category | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    filters = EventSearchFilters(name, venue, category, date_from, date_to, min_price, max_price)
    return EventService(db).search(filters)


@router.get("/{event_id}", response_model=EventOut, dependencies=[Depends(get_current_user)])
def get_event(event_id: int, db: Session = Depends(get_db)):
    return EventService(db).get(event_id)


@router.put("/{event_id}", response_model=EventOut, dependencies=[Depends(require_admin)])
def update_event(event_id: int, payload: EventUpdate, db: Session = Depends(get_db)):
    return EventService(db).update(event_id, payload.changes())


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_admin)])
def delete_event(event_id: int, db: Session = Depends(get_db)):
    EventService(db).delete(event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{event_id}/add-seats", response_model=EventOut, dependencies=[Depends(require_admin)])
def add_seats(event_id: int, payload: AddSeatsRequest, db: Session = Depends(get_db)):
    return EventService(db).add_seats(event_id, payload.seats)
