import pytest

from notes_api.models import CONTENT_MAX_LENGTH, TITLE_MAX_LENGTH

VALID = {"title": "Title", "content": "Content"}


@pytest.mark.parametrize(
    ("payload", "bad_field"),
    [
        pytest.param({"content": "x"}, "title", id="missing-title"),
        pytest.param({"title": "x"}, "content", id="missing-content"),
        pytest.param({**VALID, "title": ""}, "title", id="empty-title"),
        pytest.param({**VALID, "title": "   "}, "title", id="whitespace-title"),
        pytest.param({**VALID, "content": ""}, "content", id="empty-content"),
        pytest.param({**VALID, "title": None}, "title", id="null-title"),
        pytest.param({**VALID, "title": 123}, "title", id="int-title"),
        pytest.param({**VALID, "content": ["a"]}, "content", id="list-content"),
        pytest.param(
            {**VALID, "title": "x" * (TITLE_MAX_LENGTH + 1)}, "title", id="title-too-long"
        ),
        pytest.param(
            {**VALID, "content": "x" * (CONTENT_MAX_LENGTH + 1)}, "content", id="content-too-long"
        ),
        pytest.param({**VALID, "id": 42}, "id", id="read-only-id"),
        pytest.param({**VALID, "priority": "high"}, "priority", id="unknown-field"),
    ],
)
def test_create_rejects_invalid_payload(client, payload, bad_field):
    response = client.post("/notes", json=payload)

    assert response.status_code == 422
    assert bad_field in response.json["errors"]["json"]


@pytest.mark.parametrize(
    ("field", "length"), [("title", TITLE_MAX_LENGTH), ("content", CONTENT_MAX_LENGTH)]
)
def test_create_accepts_max_length(client, field, length):
    response = client.post("/notes", json={**VALID, field: "x" * length})

    assert response.status_code == 201


def test_create_rejects_non_json_body(client):
    response = client.post("/notes", data="title=x", content_type="text/plain")

    assert response.status_code == 422


def test_create_rejects_json_array(client):
    response = client.post("/notes", json=[VALID])

    assert response.status_code == 422


def test_error_response_has_consistent_shape(client):
    response = client.post("/notes", json={})

    assert set(response.json) == {"code", "status", "errors"}
    assert response.json["code"] == 422


def test_method_not_allowed_returns_json(client):
    response = client.delete("/notes")

    assert response.status_code == 405
    assert response.json["code"] == 405
