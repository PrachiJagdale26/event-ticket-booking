"""Many people racing for the last seats must never oversell an event."""
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from tests.helpers import create_event, create_user, login_headers, seats_left


def test_concurrent_bookings_never_oversell(app, client, admin_headers):
    event = create_event(client, admin_headers, seats_available=5)
    buyers = []
    for n in range(12):
        create_user(app, email=f"buyer{n}@example.com")
        buyers.append(login_headers(client, f"buyer{n}@example.com"))

    def attempt(headers):
        with TestClient(app) as own_client:  # separate client per thread
            return own_client.post(f"/api/events/{event['id']}/book", json={"tickets": 1}, headers=headers)

    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(attempt, buyers))

    successes = [r for r in results if r.status_code == 201]
    failures = [r for r in results if r.status_code != 201]
    assert len(successes) == 5
    assert all(r.status_code == 400 for r in failures)
    assert seats_left(client, admin_headers, event["id"]) == 0
