from sqlalchemy.exc import OperationalError

from notes_api import __version__
from notes_api.extensions import db


def test_health_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json == {"status": "ok", "database": "ok"}


def test_health_returns_503_when_database_is_down(client, monkeypatch):
    def broken_execute(*args, **kwargs):
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    monkeypatch.setattr(db.session, "execute", broken_execute)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json["message"] == "Database unavailable."


def test_index_lists_docs_and_version(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json["version"] == __version__
    assert response.json["docs"] == "/docs"
