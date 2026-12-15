"""Registration and login: POST /api/auth/register, POST /api/auth/login."""

VALID_USER = {"name": "Asha Rao", "email": "asha@example.com", "password": "s3cret-pass"}


def register(client, **overrides):
    return client.post("/api/auth/register", json={**VALID_USER, **overrides})


class TestRegister:
    def test_creates_user_and_returns_public_profile(self, client):
        response = register(client)

        assert response.status_code == 201
        body = response.json()
        assert body["email"] == "asha@example.com"
        assert body["name"] == "Asha Rao"
        assert body["role"] == "user"
        assert "id" in body
        assert "password" not in body and "password_hash" not in body

    def test_email_is_normalised_to_lowercase(self, client):
        response = register(client, email="  Asha@Example.COM ")

        assert response.status_code == 201
        assert response.json()["email"] == "asha@example.com"

    def test_rejects_duplicate_email(self, client):
        register(client)

        response = register(client, email="ASHA@example.com")

        assert response.status_code == 409
        assert response.json()["detail"] == "An account with this email already exists"

    def test_cannot_self_assign_admin_role(self, client):
        response = register(client, role="admin")

        assert response.status_code == 201
        assert response.json()["role"] == "user"

    def test_rejects_invalid_email(self, client):
        assert register(client, email="not-an-email").status_code == 422

    def test_rejects_short_password(self, client):
        assert register(client, password="short").status_code == 422

    def test_rejects_blank_name(self, client):
        assert register(client, name="   ").status_code == 422


class TestLogin:
    def test_returns_bearer_token_and_user(self, client):
        register(client)

        response = client.post(
            "/api/auth/login", json={"email": "asha@example.com", "password": "s3cret-pass"}
        )

        assert response.status_code == 200
        body = response.json()
        assert body["token_type"] == "bearer"
        assert isinstance(body["access_token"], str) and body["access_token"]
        assert body["user"]["email"] == "asha@example.com"

    def test_login_email_is_case_insensitive(self, client):
        register(client)

        response = client.post(
            "/api/auth/login", json={"email": "ASHA@example.com", "password": "s3cret-pass"}
        )

        assert response.status_code == 200

    def test_rejects_wrong_password(self, client):
        register(client)

        response = client.post(
            "/api/auth/login", json={"email": "asha@example.com", "password": "wrong-pass"}
        )

        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid email or password"

    def test_rejects_unknown_email_with_same_message(self, client):
        response = client.post(
            "/api/auth/login", json={"email": "nobody@example.com", "password": "whatever1"}
        )

        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid email or password"
