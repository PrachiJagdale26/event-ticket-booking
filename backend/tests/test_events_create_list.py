"""POST /api/events (admin) and GET /api/events (upcoming only)."""
from tests.helpers import create_event, event_payload, in_days, insert_event


class TestCreateEvent:
    def test_admin_creates_event(self, client, admin_headers):
        response = client.post("/api/events", json=event_payload(), headers=admin_headers)

        assert response.status_code == 201
        body = response.json()
        assert isinstance(body["id"], int)
        assert body["event_code"] == "ROCK-2027"
        assert body["name"] == "Rock Night"
        assert body["venue"] == "Arena Hall"
        assert body["category"] == "concert"
        assert body["ticket_price"] == 49.99
        assert body["seats_available"] == 100
        assert body["starts_at"].endswith("Z")

    def test_event_code_is_trimmed_and_uppercased(self, client, admin_headers):
        body = create_event(client, admin_headers, event_code="  jazz-01 ")

        assert body["event_code"] == "JAZZ-01"

    def test_rejects_duplicate_event_code(self, client, admin_headers):
        create_event(client, admin_headers, event_code="ROCK-2027")

        response = client.post(
            "/api/events", json=event_payload(event_code="rock-2027", name="Other"), headers=admin_headers
        )

        assert response.status_code == 409
        assert response.json()["detail"] == "An event with code 'ROCK-2027' already exists"

    def test_regular_user_cannot_create_event(self, client, user_headers):
        response = client.post("/api/events", json=event_payload(), headers=user_headers)

        assert response.status_code == 403
        assert response.json()["detail"] == "Admin access required"

    def test_anonymous_cannot_create_event(self, client):
        assert client.post("/api/events", json=event_payload()).status_code == 401

    def test_rejects_event_in_the_past(self, client, admin_headers):
        response = client.post(
            "/api/events", json=event_payload(starts_at=in_days(-1).isoformat()), headers=admin_headers
        )

        assert response.status_code == 422
        assert "future" in response.json()["detail"]

    def test_rejects_date_without_timezone(self, client, admin_headers):
        response = client.post(
            "/api/events", json=event_payload(starts_at="2030-01-01T19:00:00"), headers=admin_headers
        )

        assert response.status_code == 422

    def test_rejects_unknown_category(self, client, admin_headers):
        response = client.post("/api/events", json=event_payload(category="circus"), headers=admin_headers)

        assert response.status_code == 422

    def test_rejects_negative_price_and_seats(self, client, admin_headers):
        assert client.post(
            "/api/events", json=event_payload(ticket_price=-1), headers=admin_headers
        ).status_code == 422
        assert client.post(
            "/api/events", json=event_payload(seats_available=-5), headers=admin_headers
        ).status_code == 422

    def test_rejects_fractional_seats(self, client, admin_headers):
        response = client.post("/api/events", json=event_payload(seats_available=10.5), headers=admin_headers)

        assert response.status_code == 422

    def test_rejects_missing_fields(self, client, admin_headers):
        payload = event_payload()
        del payload["venue"]

        response = client.post("/api/events", json=payload, headers=admin_headers)

        assert response.status_code == 422
        assert "venue" in response.json()["detail"]


class TestListEvents:
    def test_requires_authentication(self, client):
        assert client.get("/api/events").status_code == 401

    def test_lists_only_upcoming_events_soonest_first(self, app, client, admin_headers, user_headers):
        create_event(client, admin_headers, event_code="LATER", starts_at=in_days(20).isoformat())
        create_event(client, admin_headers, event_code="SOONER", starts_at=in_days(2).isoformat())
        insert_event(app, event_code="GONE", starts_at=in_days(-3))

        response = client.get("/api/events", headers=user_headers)

        assert response.status_code == 200
        assert [event["event_code"] for event in response.json()] == ["SOONER", "LATER"]

    def test_empty_list_when_no_events(self, client, user_headers):
        assert client.get("/api/events", headers=user_headers).json() == []
