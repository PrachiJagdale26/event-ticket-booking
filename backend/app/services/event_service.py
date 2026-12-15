"""Use cases for managing and browsing events."""
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors import ConflictError
from app.models import Event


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

    def list_upcoming(self) -> list[Event]:
        query = select(Event).where(Event.starts_at > datetime.now(timezone.utc)).order_by(Event.starts_at)
        return list(self.db.scalars(query))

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
