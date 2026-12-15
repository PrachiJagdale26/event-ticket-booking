"""GET /api/bookings/me and POST /api/bookings/:id/cancel."""
import pytest

from tests.helpers import create_event, create_user, login_headers, move_event_to_past, seats_left


@pytest.fixture
def event(client, admin_headers):
    return create_event(client, admin_headers, ticket_price=20, seats_available=10)


@pytest.fixture
def other_headers(app, client):
    create_user(app, email="other@example.com")
    return login_headers(client, "other@example.com")


def book(client, headers, event_id, tickets=2):
    response = client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def cancel(client, headers, booking_id):
    return client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)


class TestMyBookings:
    def test_lists_only_my_bookings_newest_first(self, client, admin_headers, user_headers, other_headers, event):
        second_event = create_event(client, admin_headers, event_code="JAZZ", name="Jazz")
        first = book(client, user_headers, event["id"])
        book(client, other_headers, event["id"])
        second = book(client, user_headers, second_event["id"], 1)

        response = client.get("/api/bookings/me", headers=user_headers)

        assert response.status_code == 200
        assert [b["id"] for b in response.json()] == [second["id"], first["id"]]

    def test_includes_cancelled_bookings(self, client, user_headers, event):
        booking = book(client, user_headers, event["id"])
        cancel(client, user_headers, booking["id"])

        mine = client.get("/api/bookings/me", headers=user_headers).json()

        assert mine[0]["status"] == "cancelled"
        assert mine[0]["can_cancel"] is False

    def test_requires_authentication(self, client):
        assert client.get("/api/bookings/me").status_code == 401


class TestCancelBooking:
    def test_owner_cancels_and_seats_are_returned(self, client, admin_headers, user_headers, event):
        booking = book(client, user_headers, event["id"], 3)
        assert seats_left(client, admin_headers, event["id"]) == 7

        response = cancel(client, user_headers, booking["id"])

        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "cancelled"
        assert body["cancelled_at"].endswith("Z")
        assert body["can_cancel"] is False
        assert seats_left(client, admin_headers, event["id"]) == 10

    def test_cannot_cancel_twice(self, client, admin_headers, user_headers, event):
        booking = book(client, user_headers, event["id"], 3)
        cancel(client, user_headers, booking["id"])

        response = cancel(client, user_headers, booking["id"])

        assert response.status_code == 409
        assert response.json()["detail"] == "This booking is already cancelled"
        assert seats_left(client, admin_headers, event["id"]) == 10  # not returned twice

    def test_other_user_cannot_cancel(self, client, admin_headers, user_headers, other_headers, event):
        booking = book(client, user_headers, event["id"], 3)

        response = cancel(client, other_headers, booking["id"])

        assert response.status_code == 403
        assert response.json()["detail"] == "You can only cancel your own bookings"
        assert seats_left(client, admin_headers, event["id"]) == 7

    def test_admin_cannot_cancel_someone_elses_booking(self, client, admin_headers, user_headers, event):
        booking = book(client, user_headers, event["id"])

        assert cancel(client, admin_headers, booking["id"]).status_code == 403

    def test_cannot_cancel_after_event_started(self, app, client, admin_headers, user_headers, event):
        booking = book(client, user_headers, event["id"], 3)
        move_event_to_past(app, event["id"])

        response = cancel(client, user_headers, booking["id"])

        assert response.status_code == 400
        assert response.json()["detail"] == "Bookings cannot be cancelled after the event has started"
        assert seats_left(client, admin_headers, event["id"]) == 7

    def test_started_event_booking_is_not_cancellable_in_listing(self, app, client, user_headers, event):
        book(client, user_headers, event["id"])
        move_event_to_past(app, event["id"])

        assert client.get("/api/bookings/me", headers=user_headers).json()[0]["can_cancel"] is False

    def test_unknown_booking_is_404(self, client, user_headers):
        response = cancel(client, user_headers, 999)

        assert response.status_code == 404
        assert response.json()["detail"] == "Booking not found"

    def test_requires_authentication(self, client):
        assert client.post("/api/bookings/1/cancel").status_code == 401


class TestDeletingEventsWithBookings:
    def test_cannot_delete_event_with_confirmed_bookings(self, client, admin_headers, user_headers, event):
        book(client, user_headers, event["id"])

        response = client.delete(f"/api/events/{event['id']}", headers=admin_headers)

        assert response.status_code == 409
        assert response.json()["detail"] == "Cannot delete an event that has confirmed bookings"

    def test_can_delete_event_whose_bookings_are_all_cancelled(self, client, admin_headers, user_headers, event):
        booking = book(client, user_headers, event["id"])
        cancel(client, user_headers, booking["id"])

        assert client.delete(f"/api/events/{event['id']}", headers=admin_headers).status_code == 204
        assert client.get("/api/bookings/me", headers=user_headers).json() == []
