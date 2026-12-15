from collections.abc import Callable, Iterator
from typing import Any

import pytest
from flask import Flask
from flask.testing import FlaskClient

from notes_api import create_app
from notes_api.extensions import db


@pytest.fixture
def app() -> Iterator[Flask]:
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    yield app
    with app.app_context():
        db.drop_all()


@pytest.fixture
def client(app: Flask) -> FlaskClient:
    return app.test_client()


@pytest.fixture
def create_note(client: FlaskClient) -> Callable[..., dict[str, Any]]:
    """Factory fixture: create a note through the API and return its JSON."""

    def _create(title: str = "Title", content: str = "Content") -> dict[str, Any]:
        response = client.post("/notes", json={"title": title, "content": content})
        assert response.status_code == 201, response.json
        return response.json

    return _create
