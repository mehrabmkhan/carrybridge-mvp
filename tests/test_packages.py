"""Tests for package CRUD routes and access control."""
import pytest
from tests.conftest import register_user, login_user


PKG_DATA = {
    "title": "Birthday Gift",
    "description": "Wrapped box",
    "origin": "Toronto",
    "destination": "Paris",
    "weight_kg": "2",
    "deadline_date": "2099-09-01",
    "offered_price": "30",
}


def _create_pkg(client):
    return client.post("/packages/create", data=PKG_DATA, follow_redirects=True)


def test_package_list_public(client):
    res = client.get("/packages/")
    assert res.status_code == 200


def test_create_package_requires_login(client):
    res = client.get("/packages/create", follow_redirects=False)
    assert res.status_code == 302


def test_create_package_success(client):
    register_user(client)
    login_user(client)
    res = _create_pkg(client)
    assert res.status_code == 200
    assert b"birthday gift" in res.data.lower() or b"posted successfully" in res.data.lower()


def test_package_detail(client):
    register_user(client)
    login_user(client)
    _create_pkg(client)
    res = client.get("/packages/1")
    assert res.status_code == 200
    assert b"birthday gift" in res.data.lower()


def test_edit_own_package(client):
    register_user(client)
    login_user(client)
    _create_pkg(client)
    res = client.post("/packages/1/edit", data={**PKG_DATA, "title": "Updated Gift"}, follow_redirects=True)
    assert res.status_code == 200


def test_cannot_edit_others_package(client):
    register_user(client, name="Alice", email="alice@example.com")
    login_user(client, email="alice@example.com")
    _create_pkg(client)
    client.get("/auth/logout")

    register_user(client, name="Bob", email="bob@example.com")
    login_user(client, email="bob@example.com")
    res = client.post("/packages/1/edit", data=PKG_DATA, follow_redirects=False)
    assert res.status_code == 403


def test_delete_own_package(client):
    register_user(client)
    login_user(client)
    _create_pkg(client)
    res = client.post("/packages/1/delete", follow_redirects=True)
    assert res.status_code == 200


def test_cannot_delete_others_package(client):
    register_user(client, name="Alice", email="alice@example.com")
    login_user(client, email="alice@example.com")
    _create_pkg(client)
    client.get("/auth/logout")

    register_user(client, name="Bob", email="bob@example.com")
    login_user(client, email="bob@example.com")
    res = client.post("/packages/1/delete", follow_redirects=False)
    assert res.status_code == 403


def test_package_not_found(client):
    res = client.get("/packages/9999")
    assert res.status_code == 404
