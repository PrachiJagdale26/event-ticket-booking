"""Shared pytest fixtures.

Every test gets its own SQLite *file* database in a temporary folder, so
tests are isolated from each other and run against a real database engine
(not an in-memory stub).
"""
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture(autouse=True)
def fast_password_hashing(monkeypatch):
    """Minimum bcrypt cost in tests; production keeps the default of 12."""
    monkeypatch.setattr("app.security.BCRYPT_ROUNDS", 4)


@pytest.fixture
def settings(tmp_path):
    return Settings(
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        jwt_secret="test-secret-key-that-is-long-enough-for-hs256",
        jwt_expire_minutes=30,
    )


@pytest.fixture
def app(settings):
    return create_app(settings)


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def user_headers(app, client):
    from tests.helpers import create_user, login_headers

    create_user(app, email="user@example.com")
    return login_headers(client, "user@example.com")


@pytest.fixture
def admin_headers(app, client):
    from app.models import Role
    from tests.helpers import create_user, login_headers

    create_user(app, email="admin@example.com", role=Role.ADMIN, name="Admin")
    return login_headers(client, "admin@example.com")
