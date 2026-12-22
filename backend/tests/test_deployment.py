"""Production concerns: serving the built frontend, database URLs, first admin."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.config import Settings
from app.main import create_app
from app.models import Role, User


@pytest.fixture
def built_frontend(tmp_path):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<!doctype html><title>Turnstile</title>", encoding="utf-8")
    (dist / "assets" / "app.js").write_text("console.log('hi')", encoding="utf-8")
    (dist / "favicon.svg").write_text("<svg/>", encoding="utf-8")
    return dist


def make_client(tmp_path, **overrides):
    settings = Settings(
        database_url=f"sqlite:///{tmp_path / 'deploy.db'}",
        jwt_secret="test-secret-key-that-is-long-enough-for-hs256",
        **overrides,
    )
    return TestClient(create_app(settings))


class TestServingFrontend:
    def test_serves_index_at_root(self, tmp_path, built_frontend):
        with make_client(tmp_path, frontend_dist=str(built_frontend)) as client:
            response = client.get("/")
        assert response.status_code == 200
        assert "Turnstile" in response.text

    def test_serves_built_assets_and_root_files(self, tmp_path, built_frontend):
        with make_client(tmp_path, frontend_dist=str(built_frontend)) as client:
            assert client.get("/assets/app.js").text == "console.log('hi')"
            assert client.get("/favicon.svg").text == "<svg/>"

    def test_client_side_routes_fall_back_to_index(self, tmp_path, built_frontend):
        with make_client(tmp_path, frontend_dist=str(built_frontend)) as client:
            response = client.get("/bookings")
        assert response.status_code == 200
        assert "Turnstile" in response.text

    def test_api_routes_are_not_swallowed(self, tmp_path, built_frontend):
        with make_client(tmp_path, frontend_dist=str(built_frontend)) as client:
            assert client.get("/api/health").json() == {"status": "ok"}
            assert client.get("/api/does-not-exist").status_code == 404

    def test_without_a_build_only_the_api_is_served(self, tmp_path):
        with make_client(tmp_path) as client:
            assert client.get("/").status_code == 404


class TestDatabaseUrl:
    @pytest.mark.parametrize(
        "given, expected",
        [
            ("postgres://u:p@host:5432/db", "postgresql+psycopg2://u:p@host:5432/db"),
            ("postgresql://u:p@host:5432/db", "postgresql+psycopg2://u:p@host:5432/db"),
            ("postgresql+psycopg2://u:p@host/db", "postgresql+psycopg2://u:p@host/db"),
            ("sqlite:///./x.db", "sqlite:///./x.db"),
        ],
    )
    def test_hosted_postgres_urls_are_normalised(self, given, expected):
        assert Settings(database_url=given).database_url == expected


class TestBootstrapAdmin:
    def test_creates_admin_from_environment_on_startup(self, tmp_path):
        with make_client(tmp_path, admin_email="Boss@Example.com", admin_password="boss-pass-123") as client:
            response = client.post("/api/auth/login", json={"email": "boss@example.com", "password": "boss-pass-123"})
        assert response.status_code == 200
        assert response.json()["user"]["role"] == "admin"

    def test_restart_does_not_duplicate_or_fail(self, tmp_path):
        for _ in range(2):
            app = create_app(Settings(
                database_url=f"sqlite:///{tmp_path / 'deploy.db'}",
                admin_email="boss@example.com", admin_password="boss-pass-123",
            ))
        with app.state.session_factory() as db:
            admins = db.scalars(select(User).where(User.role == Role.ADMIN)).all()
        assert len(admins) == 1

    def test_seeds_demo_events_when_asked(self, tmp_path):
        with make_client(tmp_path, seed_demo=True, admin_email="boss@example.com", admin_password="boss-pass-123") as client:
            token = client.post(
                "/api/auth/login", json={"email": "boss@example.com", "password": "boss-pass-123"}
            ).json()["access_token"]
            events = client.get("/api/events", headers={"Authorization": f"Bearer {token}"}).json()
        assert len(events) >= 6


def test_postgres_engine_checks_connections_before_use():
    # Neon suspends idle databases, which drops pooled connections.
    from app.database import build_engine

    engine = build_engine("postgresql+psycopg2://user:pw@db.example.com/tickets")

    assert engine.pool._pre_ping is True
