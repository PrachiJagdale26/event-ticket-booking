"""Small helpers shared by API tests."""
from datetime import datetime, timedelta, timezone

from app.models import Role
from app.services.auth_service import AuthService


def create_user(app, email="user@example.com", password="password123", role=Role.USER, name="Test User"):
    with app.state.session_factory() as db:
        return AuthService(db).register(name, email, password, role=role)


def login_headers(client, email="user@example.com", password="password123"):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def in_days(days: float) -> datetime:
    return datetime.now(timezone.utc) + timedelta(days=days)


def event_payload(**overrides) -> dict:
    """A valid POST /api/events body, with optional overrides."""
    payload = {
        "event_code": "ROCK-2027",
        "name": "Rock Night",
        "venue": "Arena Hall",
        "category": "concert",
        "starts_at": in_days(30).isoformat(),
        "ticket_price": 49.99,
        "seats_available": 100,
    }
    payload.update(overrides)
    return payload


def create_event(client, admin_headers, **overrides) -> dict:
    response = client.post("/api/events", json=event_payload(**overrides), headers=admin_headers)
    assert response.status_code == 201, response.text
    return response.json()


def insert_event(app, **overrides):
    """Insert an event straight into the database (e.g. one already in the past)."""
    from app.models import Category, Event

    fields = {
        "event_code": "PAST-1",
        "name": "Past Show",
        "venue": "Old Hall",
        "category": Category.THEATRE,
        "starts_at": in_days(-1),
        "ticket_price": 10,
        "seats_available": 50,
    }
    fields.update(overrides)
    with app.state.session_factory() as db:
        event = Event(**fields)
        db.add(event)
        db.commit()
        db.refresh(event)
        return event


def seats_left(client, headers, event_id) -> int:
    return client.get(f"/api/events/{event_id}", headers=headers).json()["seats_available"]


def move_event_to_past(app, event_id: int) -> None:
    """Simulate time passing: the event has now started."""
    from app.models import Event

    with app.state.session_factory() as db:
        db.get(Event, event_id).starts_at = in_days(-0.01)
        db.commit()
