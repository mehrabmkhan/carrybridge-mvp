"""
Shared pytest fixtures for CarryBridge tests.
"""
import os
import pytest
from app import create_app, init_db


@pytest.fixture
def app():
    """Create a test Flask app with an isolated temp DB."""
    app = create_app("testing")
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    with app.app_context():
        init_db(app)
    yield app
    # Cleanup
    if os.path.exists(app.config["DATABASE"]):
        os.remove(app.config["DATABASE"])


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def runner(app):
    return app.test_cli_runner()


# Helper to register and log in a user during tests
def register_user(client, name="Test User", email="test@example.com", password="password123"):
    return client.post("/auth/register", data={
        "name": name,
        "email": email,
        "password": password,
        "confirm_password": password,
    }, follow_redirects=True)


def login_user(client, email="test@example.com", password="password123"):
    return client.post("/auth/login", data={
        "email": email,
        "password": password,
    }, follow_redirects=True)
