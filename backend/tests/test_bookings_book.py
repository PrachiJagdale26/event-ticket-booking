"""POST /api/events/:id/book."""
import pytest

from tests.helpers import create_event, insert_event, seats_left


@pytest.fixture
def event(client, admin_headers):
    return create_event(client, admin_headers, ticket_price=25.5, seats_available=10)


def book(client, headers, event_id, tickets):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)


class TestSuccessfulBooking:
    def test_creates_confirmed_booking_with_total_price(self, client, user_headers, event):
        response = book(client, user_headers, event["id"], 2)

        assert response.status_code == 201
        body = response.json()
        assert body["tickets"] == 2
        assert body["unit_price"] == 25.5
        assert body["total_price"] == 51.0
        assert body["status"] == "confirmed"
        assert body["booked_at"].endswith("Z")
        assert body["cancelled_at"] is None
        assert body["event"]["id"] == event["id"]
        assert body["event"]["name"] == "Rock Night"
        assert body["can_cancel"] is True

    def test_reduces_seats_available_by_ticket_count(self, client, admin_headers, user_headers, event):
        book(client, user_headers, event["id"], 3)

        assert seats_left(client, admin_headers, event["id"]) == 7

    def test_can_book_every_remaining_seat(self, client, admin_headers, user_headers, event):
        assert book(client, user_headers, event["id"], 10).status_code == 201
        assert seats_left(client, admin_headers, event["id"]) == 0

    def test_total_price_uses_price_at_time_of_booking(self, client, admin_headers, user_headers, event):
        booking = book(client, user_headers, event["id"], 2).json()

        client.put(f"/api/events/{event['id']}", json={"ticket_price": 99}, headers=admin_headers)

        mine = client.get("/api/bookings/me", headers=user_headers).json()
        assert mine[0]["id"] == booking["id"]
        assert mine[0]["total_price"] == 51.0


class TestRejectedBooking:
    @pytest.mark.parametrize("tickets", [0, -1, 2.5, "2", True, None])
    def test_rejects_ticket_counts_that_are_not_whole_numbers_of_at_least_one(
        self, client, admin_headers, user_headers, event, tickets
    ):
        response = book(client, user_headers, event["id"], tickets)

        assert response.status_code == 422
        assert "tickets" in response.json()["detail"]
        assert seats_left(client, admin_headers, event["id"]) == 10

    def test_rejects_missing_ticket_count(self, client, user_headers, event):
        response = client.post(f"/api/events/{event['id']}/book", json={}, headers=user_headers)

        assert response.status_code == 422

    def test_rejects_more_tickets_than_seats_available(self, client, admin_headers, user_headers, event):
        response = book(client, user_headers, event["id"], 11)

        assert response.status_code == 400
        assert response.json()["detail"] == "Only 10 seats available"
        assert seats_left(client, admin_headers, event["id"]) == 10

    def test_rejects_booking_a_sold_out_event(self, client, admin_headers, user_headers, event):
        book(client, user_headers, event["id"], 10)

        response = book(client, user_headers, event["id"], 1)

        assert response.status_code == 400
        assert response.json()["detail"] == "This event is sold out"

    def test_rejects_booking_an_event_that_has_started(self, app, client, user_headers):
        past = insert_event(app, seats_available=50)

        response = book(client, user_headers, past.id, 1)

        assert response.status_code == 400
        assert response.json()["detail"] == "This event has already started"

    def test_unknown_event_is_404(self, client, user_headers):
        assert book(client, user_headers, 999, 1).status_code == 404

    def test_requires_authentication(self, client, event):
        assert client.post(f"/api/events/{event['id']}/book", json={"tickets": 1}).status_code == 401

    def test_failed_booking_creates_no_record(self, client, user_headers, event):
        book(client, user_headers, event["id"], 99)

        assert client.get("/api/bookings/me", headers=user_headers).json() == []
