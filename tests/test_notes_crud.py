import re
import time

ISO_UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


class TestCreate:
    def test_returns_201_with_note_and_location(self, client):
        response = client.post("/notes", json={"title": "First", "content": "Hello"})

        assert response.status_code == 201
        note = response.json
        assert note["title"] == "First"
        assert note["content"] == "Hello"
        assert isinstance(note["id"], int)
        assert ISO_UTC.match(note["created_at"])
        assert note["created_at"] == note["updated_at"]
        assert response.headers["Location"] == f"/notes/{note['id']}"

    def test_strips_surrounding_whitespace(self, client):
        response = client.post("/notes", json={"title": "  Spaced  ", "content": "\tbody\n"})

        assert response.status_code == 201
        assert response.json["title"] == "Spaced"
        assert response.json["content"] == "body"

    def test_unicode_is_preserved(self, client):
        response = client.post("/notes", json={"title": "Zażółć", "content": "gęślą jaźń ✓"})

        assert response.status_code == 201
        assert client.get(response.headers["Location"]).json["title"] == "Zażółć"


class TestRead:
    def test_get_existing_note(self, client, create_note):
        note = create_note()

        response = client.get(f"/notes/{note['id']}")

        assert response.status_code == 200
        assert response.json == note

    def test_get_missing_note_returns_404(self, client):
        response = client.get("/notes/999")

        assert response.status_code == 404
        assert response.json["message"] == "Note 999 not found."

    def test_non_integer_id_returns_404(self, client):
        assert client.get("/notes/abc").status_code == 404


class TestUpdate:
    def test_put_replaces_both_fields(self, client, create_note):
        note = create_note(title="Old", content="Old body")

        response = client.put(f"/notes/{note['id']}", json={"title": "New", "content": "New body"})

        assert response.status_code == 200
        assert response.json["title"] == "New"
        assert response.json["content"] == "New body"
        assert response.json["created_at"] == note["created_at"]

    def test_put_requires_all_fields(self, client, create_note):
        note = create_note()

        response = client.put(f"/notes/{note['id']}", json={"title": "Only title"})

        assert response.status_code == 422
        assert "content" in response.json["errors"]["json"]

    def test_patch_updates_only_given_field(self, client, create_note):
        note = create_note(title="Keep me", content="Old")

        response = client.patch(f"/notes/{note['id']}", json={"content": "New"})

        assert response.status_code == 200
        assert response.json["title"] == "Keep me"
        assert response.json["content"] == "New"

    def test_patch_bumps_updated_at(self, client, create_note):
        note = create_note()
        time.sleep(1.1)  # timestamps have second precision

        response = client.patch(f"/notes/{note['id']}", json={"title": "Changed"})

        assert response.json["updated_at"] > note["updated_at"]
        assert response.json["created_at"] == note["created_at"]

    def test_patch_with_empty_body_returns_422(self, client, create_note):
        note = create_note()

        response = client.patch(f"/notes/{note['id']}", json={})

        assert response.status_code == 422
        assert response.json["errors"]["json"]["_schema"] == [
            "Provide at least one of: title, content."
        ]

    def test_patch_cannot_blank_out_title(self, client, create_note):
        note = create_note()

        response = client.patch(f"/notes/{note['id']}", json={"title": "   "})

        assert response.status_code == 422

    def test_update_missing_note_returns_404(self, client):
        assert client.put("/notes/999", json={"title": "a", "content": "b"}).status_code == 404
        assert client.patch("/notes/999", json={"title": "a"}).status_code == 404


class TestDelete:
    def test_delete_returns_204_and_removes_note(self, client, create_note):
        note = create_note()

        response = client.delete(f"/notes/{note['id']}")

        assert response.status_code == 204
        assert response.data == b""
        assert client.get(f"/notes/{note['id']}").status_code == 404

    def test_delete_missing_note_returns_404(self, client):
        assert client.delete("/notes/999").status_code == 404


def test_full_lifecycle(client):
    """End-to-end happy path: create → read → update → list → delete."""
    created = client.post("/notes", json={"title": "Lifecycle", "content": "v1"}).json
    note_url = f"/notes/{created['id']}"

    assert client.get(note_url).json["content"] == "v1"
    assert client.patch(note_url, json={"content": "v2"}).json["content"] == "v2"
    assert [n["id"] for n in client.get("/notes").json] == [created["id"]]
    assert client.delete(note_url).status_code == 204
    assert client.get("/notes").json == []
