"""Shared pytest fixtures that use the real application stack."""

from __future__ import annotations

import pytest

from app import app
from app.services import GameManager
from app.services.User import User


@pytest.fixture(scope="session")
def flask_app():
    """Expose the real Flask app in testing mode."""
    app.config["TESTING"] = True
    return app


@pytest.fixture(autouse=True)
def reset_game_manager():
    """Reset the singleton user so tests do not leak state."""
    GameManager.user = User("PytestDetective")
    GameManager.user.has_evidence_testimony = []
    GameManager.user.has_evidence_others = []
    GameManager.user.action_log = []
    yield


@pytest.fixture
def client(flask_app):
    """Provide a Flask test client that hits the real blueprints."""
    with flask_app.test_client() as test_client:
        yield test_client

