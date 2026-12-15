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
