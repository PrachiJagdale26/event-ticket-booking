"""GET /api/events/search - filters combine with AND and only match upcoming events."""
from datetime import timedelta

import pytest

from tests.helpers import create_event, in_days, insert_event


@pytest.fixture
def catalogue(app, client, admin_headers):
    base = in_days(10).replace(hour=12, minute=0, second=0, microsecond=0)
    create_event(client, admin_headers, event_code="ROCK", name="Rock Night", venue="Arena Hall",
                 category="concert", ticket_price=50, starts_at=base.isoformat())
    create_event(client, admin_headers, event_code="JAZZ", name="Smooth Jazz Evening", venue="Blue Room",
                 category="concert", ticket_price=30, starts_at=(base + timedelta(days=5)).isoformat())
    create_event(client, admin_headers, event_code="PYCON", name="PyCon India", venue="Convention Centre",
                 category="conference", ticket_price=120, starts_at=(base + timedelta(days=20)).isoformat())
    create_event(client, admin_headers, event_code="DERBY", name="City Derby", venue="Arena Stadium",
                 category="sports", ticket_price=75, starts_at=(base + timedelta(days=40)).isoformat())
    insert_event(app, event_code="OLDROCK", name="Rock Night Classic", venue="Arena Hall")  # in the past
    return base


def search(client, headers, **params):
    response = client.get("/api/events/search", params=params, headers=headers)
    assert response.status_code == 200, response.text
    return [event["event_code"] for event in response.json()]


def test_requires_authentication(client):
    assert client.get("/api/events/search").status_code == 401


def test_no_filters_returns_all_upcoming(client, user_headers, catalogue):
    assert search(client, user_headers) == ["ROCK", "JAZZ", "PYCON", "DERBY"]


def test_name_is_partial_and_case_insensitive(client, user_headers, catalogue):
    assert search(client, user_headers, name="rock") == ["ROCK"]


def test_venue_is_partial_and_case_insensitive(client, user_headers, catalogue):
    assert search(client, user_headers, venue="arena") == ["ROCK", "DERBY"]


def test_category_exact_match(client, user_headers, catalogue):
    assert search(client, user_headers, category="concert") == ["ROCK", "JAZZ"]


def test_price_range_is_inclusive(client, user_headers, catalogue):
    assert search(client, user_headers, min_price=30, max_price=75) == ["ROCK", "JAZZ", "DERBY"]


def test_date_range_is_inclusive_of_whole_days(client, user_headers, catalogue):
    start = catalogue.date()
    end = (catalogue + timedelta(days=20)).date()

    assert search(client, user_headers, date_from=start.isoformat(), date_to=end.isoformat()) == [
        "ROCK", "JAZZ", "PYCON",
    ]


def test_filters_combine(client, user_headers, catalogue):
    assert search(client, user_headers, category="concert", max_price=40) == ["JAZZ"]


def test_no_match_returns_empty_list(client, user_headers, catalogue):
    assert search(client, user_headers, name="opera") == []


def test_rejects_inverted_price_range(client, user_headers):
    response = client.get("/api/events/search", params={"min_price": 100, "max_price": 10}, headers=user_headers)

    assert response.status_code == 400
    assert response.json()["detail"] == "min_price cannot be greater than max_price"


def test_rejects_inverted_date_range(client, user_headers):
    response = client.get(
        "/api/events/search", params={"date_from": "2030-02-01", "date_to": "2030-01-01"}, headers=user_headers
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "date_from cannot be after date_to"


def test_rejects_unknown_category_and_bad_values(client, user_headers):
    for params in ({"category": "circus"}, {"min_price": -1}, {"date_from": "not-a-date"}):
        assert client.get("/api/events/search", params=params, headers=user_headers).status_code == 422, params


def test_like_wildcards_in_input_are_matched_literally(client, user_headers, catalogue):
    assert search(client, user_headers, name="%") == []
    assert search(client, user_headers, name="_") == []
