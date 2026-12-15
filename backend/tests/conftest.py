"""Shared pytest fixtures.

Every test gets its own SQLite *file* database in a temporary folder, so
tests are isolated from each other and run against a real database engine
(not an in-memory stub).
"""
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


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
