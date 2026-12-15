"""GET/PUT/DELETE /api/events/:id and POST /api/events/:id/add-seats."""
from tests.helpers import create_event, in_days


class TestGetEvent:
    def test_returns_single_event(self, client, admin_headers, user_headers):
        event = create_event(client, admin_headers)

        response = client.get(f"/api/events/{event['id']}", headers=user_headers)

        assert response.status_code == 200
        assert response.json()["event_code"] == "ROCK-2027"

    def test_unknown_event_is_404(self, client, user_headers):
        response = client.get("/api/events/999", headers=user_headers)

        assert response.status_code == 404
        assert response.json()["detail"] == "Event not found"


class TestUpdateEvent:
    def test_admin_updates_some_fields(self, client, admin_headers):
        event = create_event(client, admin_headers)

        response = client.put(
            f"/api/events/{event['id']}",
            json={"name": "Rock Night II", "ticket_price": 60},
            headers=admin_headers,
        )

        assert response.status_code == 200
        body = response.json()
        assert body["name"] == "Rock Night II"
        assert body["ticket_price"] == 60
        assert body["venue"] == "Arena Hall"  # untouched fields keep their values

    def test_keeping_its_own_code_is_not_a_conflict(self, client, admin_headers):
        event = create_event(client, admin_headers, event_code="ROCK-2027")

        response = client.put(
            f"/api/events/{event['id']}", json={"event_code": "rock-2027"}, headers=admin_headers
        )

        assert response.status_code == 200

    def test_rejects_code_used_by_another_event(self, client, admin_headers):
        create_event(client, admin_headers, event_code="TAKEN")
        event = create_event(client, admin_headers, event_code="MINE")

        response = client.put(f"/api/events/{event['id']}", json={"event_code": "taken"}, headers=admin_headers)

        assert response.status_code == 409
        assert response.json()["detail"] == "An event with code 'TAKEN' already exists"
        assert client.get(f"/api/events/{event['id']}", headers=admin_headers).json()["event_code"] == "MINE"

    def test_rejects_moving_event_into_the_past(self, client, admin_headers):
        event = create_event(client, admin_headers)

        response = client.put(
            f"/api/events/{event['id']}", json={"starts_at": in_days(-2).isoformat()}, headers=admin_headers
        )

        assert response.status_code == 422

    def test_seat_count_is_changed_via_add_seats_not_update(self, client, admin_headers):
        event = create_event(client, admin_headers)

        response = client.put(f"/api/events/{event['id']}", json={"seats_available": 5}, headers=admin_headers)

        assert response.status_code == 422

    def test_rejects_null_for_required_fields(self, client, admin_headers):
        event = create_event(client, admin_headers)

        for field in ("event_code", "name", "venue", "category", "starts_at", "ticket_price"):
            response = client.put(f"/api/events/{event['id']}", json={field: None}, headers=admin_headers)
            assert response.status_code == 422, field

    def test_description_can_be_cleared(self, client, admin_headers):
        event = create_event(client, admin_headers, description="Bring earplugs")

        response = client.put(f"/api/events/{event['id']}", json={"description": None}, headers=admin_headers)

        assert response.status_code == 200
        assert response.json()["description"] is None

    def test_rejects_empty_update(self, client, admin_headers):
        event = create_event(client, admin_headers)

        assert client.put(f"/api/events/{event['id']}", json={}, headers=admin_headers).status_code == 422

    def test_regular_user_cannot_update(self, client, admin_headers, user_headers):
        event = create_event(client, admin_headers)

        response = client.put(f"/api/events/{event['id']}", json={"name": "Hacked"}, headers=user_headers)

        assert response.status_code == 403

    def test_unknown_event_is_404(self, client, admin_headers):
        assert client.put("/api/events/999", json={"name": "X"}, headers=admin_headers).status_code == 404


class TestDeleteEvent:
    def test_admin_deletes_event(self, client, admin_headers):
        event = create_event(client, admin_headers)

        response = client.delete(f"/api/events/{event['id']}", headers=admin_headers)

        assert response.status_code == 204
        assert client.get(f"/api/events/{event['id']}", headers=admin_headers).status_code == 404

    def test_regular_user_cannot_delete(self, client, admin_headers, user_headers):
        event = create_event(client, admin_headers)

        assert client.delete(f"/api/events/{event['id']}", headers=user_headers).status_code == 403

    def test_unknown_event_is_404(self, client, admin_headers):
        assert client.delete("/api/events/999", headers=admin_headers).status_code == 404


class TestAddSeats:
    def test_admin_adds_seats(self, client, admin_headers):
        event = create_event(client, admin_headers, seats_available=100)

        response = client.post(f"/api/events/{event['id']}/add-seats", json={"seats": 50}, headers=admin_headers)

        assert response.status_code == 200
        assert response.json()["seats_available"] == 150

    def test_rejects_zero_negative_fractional_and_non_numeric_seats(self, client, admin_headers):
        event = create_event(client, admin_headers, seats_available=100)

        for bad in (0, -3, 2.5, "10", True, None):
            response = client.post(
                f"/api/events/{event['id']}/add-seats", json={"seats": bad}, headers=admin_headers
            )
            assert response.status_code == 422, bad

        assert client.get(f"/api/events/{event['id']}", headers=admin_headers).json()["seats_available"] == 100

    def test_regular_user_cannot_add_seats(self, client, admin_headers, user_headers):
        event = create_event(client, admin_headers)

        response = client.post(f"/api/events/{event['id']}/add-seats", json={"seats": 5}, headers=user_headers)

        assert response.status_code == 403

    def test_unknown_event_is_404(self, client, admin_headers):
        assert client.post("/api/events/999/add-seats", json={"seats": 5}, headers=admin_headers).status_code == 404
