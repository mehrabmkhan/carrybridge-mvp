"""Tests for the booking workflow and state machine."""
import pytest
from tests.conftest import register_user, login_user


TRIP_DATA = {
    "origin": "New York", "destination": "London",
    "departure_date": "2099-08-01", "arrival_date": "2099-08-02",
    "max_weight_kg": "5", "price_per_kg": "10", "notes": "",
}
PKG_DATA = {
    "title": "Book", "description": "Novel",
    "origin": "New York", "destination": "London",
    "weight_kg": "1", "deadline_date": "2099-09-01", "offered_price": "15",
}


def _setup_traveler_and_sender(client):
    """Register traveler (Alice) who posts a trip, and sender (Bob) who posts a package."""
    register_user(client, name="Alice", email="alice@example.com")
    login_user(client, email="alice@example.com")
    client.post("/trips/create", data=TRIP_DATA)
    client.get("/auth/logout")

    register_user(client, name="Bob", email="bob@example.com")
    login_user(client, email="bob@example.com")
    client.post("/packages/create", data=PKG_DATA)


def test_sender_can_create_booking(client):
    _setup_traveler_and_sender(client)
    res = client.post("/bookings/create", data={
        "package_id": 1, "trip_id": 1, "message": "Please carry carefully",
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"pending" in res.data.lower() or b"waiting" in res.data.lower()


def test_prevent_duplicate_booking(client):
    _setup_traveler_and_sender(client)
    client.post("/bookings/create", data={"package_id": 1, "trip_id": 1, "message": ""})
    res = client.post("/bookings/create", data={
        "package_id": 1, "trip_id": 1, "message": "",
    }, follow_redirects=True)
    assert b"already booked" in res.data.lower()


def test_non_sender_cannot_book(client):
    """Alice is the traveler (not sender of package). She shouldn't be able to book."""
    _setup_traveler_and_sender(client)
    client.get("/auth/logout")
    login_user(client, email="alice@example.com")
    res = client.post("/bookings/create", data={
        "package_id": 1, "trip_id": 1, "message": "",
    }, follow_redirects=True)
    assert b"your own packages" in res.data.lower()


def test_traveler_can_accept_booking(client):
    _setup_traveler_and_sender(client)
    client.post("/bookings/create", data={"package_id": 1, "trip_id": 1, "message": ""})
    client.get("/auth/logout")

    login_user(client, email="alice@example.com")
    res = client.post("/bookings/1/update", data={"status": "accepted"}, follow_redirects=True)
    assert res.status_code == 200
    assert b"accepted" in res.data.lower()


def test_traveler_can_reject_booking(client):
    _setup_traveler_and_sender(client)
    client.post("/bookings/create", data={"package_id": 1, "trip_id": 1, "message": ""})
    client.get("/auth/logout")

    login_user(client, email="alice@example.com")
    res = client.post("/bookings/1/update", data={"status": "rejected"}, follow_redirects=True)
    assert res.status_code == 200
    assert b"rejected" in res.data.lower()


def test_traveler_can_mark_completed(client):
    _setup_traveler_and_sender(client)
    client.post("/bookings/create", data={"package_id": 1, "trip_id": 1, "message": ""})
    client.get("/auth/logout")

    login_user(client, email="alice@example.com")
    client.post("/bookings/1/update", data={"status": "accepted"})
    res = client.post("/bookings/1/update", data={"status": "completed"}, follow_redirects=True)
    assert res.status_code == 200
    assert b"completed" in res.data.lower()


def test_sender_can_cancel_booking(client):
    _setup_traveler_and_sender(client)
    client.post("/bookings/create", data={"package_id": 1, "trip_id": 1, "message": ""})
    res = client.post("/bookings/1/update", data={"status": "cancelled"}, follow_redirects=True)
    assert res.status_code == 200
    assert b"cancelled" in res.data.lower()


def test_invalid_status_transition(client):
    """Sender cannot accept a booking (traveler-only action)."""
    _setup_traveler_and_sender(client)
    client.post("/bookings/create", data={"package_id": 1, "trip_id": 1, "message": ""})
    res = client.post("/bookings/1/update", data={"status": "accepted"}, follow_redirects=True)
    # The sender tries to 'accept' — this should be denied
    assert b"cannot change" in res.data.lower()


def test_booking_detail_accessible_to_parties(client):
    _setup_traveler_and_sender(client)
    client.post("/bookings/create", data={"package_id": 1, "trip_id": 1, "message": ""})
    res = client.get("/bookings/1")
    assert res.status_code == 200


def test_booking_detail_denied_to_stranger(client):
    _setup_traveler_and_sender(client)
    client.post("/bookings/create", data={"package_id": 1, "trip_id": 1, "message": ""})
    client.get("/auth/logout")

    register_user(client, name="Eve", email="eve@example.com")
    login_user(client, email="eve@example.com")
    res = client.get("/bookings/1")
    assert res.status_code == 403
