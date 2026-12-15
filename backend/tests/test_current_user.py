"""GET /api/auth/me and token handling shared by all protected endpoints."""
from datetime import datetime, timedelta, timezone

import jwt


def test_returns_logged_in_user(client, user_headers):
    response = client.get("/api/auth/me", headers=user_headers)

    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"
    assert response.json()["role"] == "user"


def test_requires_a_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


def test_rejects_a_garbage_token(client):
    response = client.get("/api/auth/me", headers={"Authorization": "Bearer not-a-jwt"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


def test_rejects_an_expired_token(client, app, user_headers):
    settings = app.state.settings
    expired = jwt.encode(
        {"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )

    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {expired}"})

    assert response.status_code == 401


def test_rejects_token_signed_with_another_secret(client, user_headers):
    forged = jwt.encode({"sub": "1"}, "some-other-secret-that-is-long-enough!", algorithm="HS256")

    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {forged}"})

    assert response.status_code == 401


def test_rejects_token_for_deleted_user(client, app, settings):
    from app.security import create_access_token

    token = create_access_token(999, settings)

    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401
