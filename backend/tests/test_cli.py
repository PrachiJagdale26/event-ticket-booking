"""The create-admin command is the only way to obtain an admin account."""
from sqlalchemy import select

from app.cli import create_admin
from app.models import Role, User


def _user(app, email):
    with app.state.session_factory() as db:
        return db.scalar(select(User).where(User.email == email))


def test_creates_a_new_admin_account(app):
    create_admin(app.state.session_factory, "Root", "Root@Example.com", "admin-pass-1")

    user = _user(app, "root@example.com")
    assert user is not None and user.role == Role.ADMIN


def test_promotes_an_existing_user_to_admin(app, client):
    client.post(
        "/api/auth/register",
        json={"name": "Asha", "email": "asha@example.com", "password": "password123"},
    )

    create_admin(app.state.session_factory, "Asha", "asha@example.com", "ignored-pass")

    assert _user(app, "asha@example.com").role == Role.ADMIN


def test_promoted_admin_can_log_in_and_is_reported_as_admin(app, client):
    create_admin(app.state.session_factory, "Root", "root@example.com", "admin-pass-1")

    response = client.post("/api/auth/login", json={"email": "root@example.com", "password": "admin-pass-1"})

    assert response.json()["user"]["role"] == "admin"


def test_seed_demo_adds_upcoming_events_once(app, client):
    from app.cli import seed_demo_events

    added_first = seed_demo_events(app.state.session_factory)
    added_again = seed_demo_events(app.state.session_factory)

    create_admin(app.state.session_factory, "Root", "root@example.com", "admin-pass-1")
    token = client.post("/api/auth/login", json={"email": "root@example.com", "password": "admin-pass-1"}).json()
    events = client.get("/api/events", headers={"Authorization": f"Bearer {token['access_token']}"}).json()
    assert added_first >= 6
    assert added_again == 0
    assert len(events) == added_first
    assert {e["category"] for e in events} >= {"concert", "conference", "sports", "theatre"}
