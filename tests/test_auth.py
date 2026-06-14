"""Tests for authentication routes: register, login, logout."""
import pytest
from tests.conftest import register_user, login_user


def test_register_success(client):
    res = register_user(client)
    assert res.status_code == 200
    assert b"log in" in res.data.lower() or b"sign in" in res.data.lower()


def test_register_duplicate_email(client):
    register_user(client)
    res = register_user(client)
    assert b"already exists" in res.data.lower()


def test_register_password_mismatch(client):
    res = client.post("/auth/register", data={
        "name": "Test",
        "email": "mismatch@example.com",
        "password": "abc123",
        "confirm_password": "xyz999",
    }, follow_redirects=True)
    assert b"do not match" in res.data.lower()


def test_register_short_password(client):
    res = client.post("/auth/register", data={
        "name": "Test",
        "email": "short@example.com",
        "password": "abc",
        "confirm_password": "abc",
    }, follow_redirects=True)
    assert b"6 characters" in res.data.lower()


def test_login_success(client):
    register_user(client)
    res = login_user(client)
    assert res.status_code == 200
    # After login we land on trips page or home
    assert b"trip" in res.data.lower() or b"carrybridge" in res.data.lower()


def test_login_wrong_password(client):
    register_user(client)
    res = client.post("/auth/login", data={
        "email": "test@example.com",
        "password": "wrongpassword",
    }, follow_redirects=True)
    assert b"invalid" in res.data.lower()


def test_login_unknown_email(client):
    res = client.post("/auth/login", data={
        "email": "nobody@example.com",
        "password": "password123",
    }, follow_redirects=True)
    assert b"invalid" in res.data.lower()


def test_logout(client):
    register_user(client)
    login_user(client)
    res = client.get("/auth/logout", follow_redirects=True)
    assert res.status_code == 200
    assert b"logged out" in res.data.lower()


def test_logout_requires_login(client):
    res = client.get("/auth/logout", follow_redirects=False)
    assert res.status_code in (302, 401)
