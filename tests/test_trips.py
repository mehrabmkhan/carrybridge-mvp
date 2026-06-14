"""Tests for trip CRUD routes and access control."""
import pytest
from tests.conftest import register_user, login_user


TRIP_DATA = {
    "origin": "New York",
    "destination": "London",
    "departure_date": "2099-08-01",
    "arrival_date": "2099-08-02",
    "max_weight_kg": "5",
    "price_per_kg": "10",
    "notes": "Fragile items OK",
}


def _create_trip(client):
    return client.post("/trips/create", data=TRIP_DATA, follow_redirects=True)


def test_trip_list_public(client):
    res = client.get("/trips/")
    assert res.status_code == 200


def test_create_trip_requires_login(client):
    res = client.get("/trips/create", follow_redirects=False)
    assert res.status_code == 302


def test_create_trip_success(client):
    register_user(client)
    login_user(client)
    res = _create_trip(client)
    assert res.status_code == 200
    assert b"new york" in res.data.lower() or b"london" in res.data.lower() or b"posted successfully" in res.data.lower()


def test_trip_detail(client):
    register_user(client)
    login_user(client)
    _create_trip(client)
    res = client.get("/trips/1")
    assert res.status_code == 200
    assert b"new york" in res.data.lower()


def test_edit_own_trip(client):
    register_user(client)
    login_user(client)
    _create_trip(client)
    res = client.post("/trips/1/edit", data={**TRIP_DATA, "notes": "Updated notes"}, follow_redirects=True)
    assert res.status_code == 200


def test_cannot_edit_others_trip(client):
    # User A creates trip
    register_user(client, name="Alice", email="alice@example.com")
    login_user(client, email="alice@example.com")
    _create_trip(client)
    client.get("/auth/logout")

    # User B tries to edit
    register_user(client, name="Bob", email="bob@example.com")
    login_user(client, email="bob@example.com")
    res = client.post("/trips/1/edit", data=TRIP_DATA, follow_redirects=False)
    assert res.status_code == 403


def test_delete_own_trip(client):
    register_user(client)
    login_user(client)
    _create_trip(client)
    res = client.post("/trips/1/delete", follow_redirects=True)
    assert res.status_code == 200


def test_cannot_delete_others_trip(client):
    register_user(client, name="Alice", email="alice@example.com")
    login_user(client, email="alice@example.com")
    _create_trip(client)
    client.get("/auth/logout")

    register_user(client, name="Bob", email="bob@example.com")
    login_user(client, email="bob@example.com")
    res = client.post("/trips/1/delete", follow_redirects=False)
    assert res.status_code == 403


def test_trip_not_found(client):
    res = client.get("/trips/9999")
    assert res.status_code == 404
