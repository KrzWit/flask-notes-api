import json

import pytest


def ids(response):
    return [note["id"] for note in response.json]


def test_empty_list(client):
    response = client.get("/notes")

    assert response.status_code == 200
    assert response.json == []


class TestSearch:
    def test_matches_title_and_content_case_insensitively(self, client, create_note):
        in_title = create_note(title="Buy MILK", content="today")
        in_content = create_note(title="Errands", content="milk and bread")
        create_note(title="Unrelated", content="nothing here")

        response = client.get("/notes", query_string={"q": "Milk"})

        assert sorted(ids(response)) == sorted([in_title["id"], in_content["id"]])

    def test_wildcard_characters_are_literal(self, client, create_note):
        literal = create_note(title="100% done")
        create_note(title="1000 done")

        assert ids(client.get("/notes", query_string={"q": "0%"})) == [literal["id"]]
        assert ids(client.get("/notes", query_string={"q": "_"})) == []

    def test_no_match_returns_empty_list(self, client, create_note):
        create_note()

        assert client.get("/notes", query_string={"q": "zzz"}).json == []


class TestSorting:
    def test_default_is_newest_first(self, client, create_note):
        first, second = create_note(), create_note()

        assert ids(client.get("/notes")) == [second["id"], first["id"]]

    @pytest.mark.parametrize(
        ("order", "expected"),
        [("asc", ["apple", "Banana", "cherry"]), ("desc", ["cherry", "Banana", "apple"])],
    )
    def test_by_title_case_insensitive(self, client, create_note, order, expected):
        for title in ("Banana", "cherry", "apple"):
            create_note(title=title)

        response = client.get("/notes", query_string={"sort": "title", "order": order})

        assert [n["title"] for n in response.json] == expected

    @pytest.mark.parametrize("params", [{"sort": "id"}, {"order": "up"}])
    def test_invalid_sort_params_return_422(self, client, params):
        response = client.get("/notes", query_string=params)

        assert response.status_code == 422
        assert set(params) <= set(response.json["errors"]["query"])


class TestPagination:
    @pytest.fixture
    def twenty_five_notes(self, create_note):
        return [create_note(title=f"Note {i:02d}") for i in range(25)]

    def test_default_page_size_is_20(self, client, twenty_five_notes):
        response = client.get("/notes")

        assert len(response.json) == 20
        meta = json.loads(response.headers["X-Pagination"])
        assert meta["total"] == 25
        assert meta["total_pages"] == 2
        assert meta["next_page"] == 2

    def test_second_page_returns_remainder(self, client, twenty_five_notes):
        response = client.get("/notes", query_string={"page": 2, "page_size": 20})

        assert len(response.json) == 5
        assert "next_page" not in json.loads(response.headers["X-Pagination"])

    def test_pages_do_not_overlap(self, client, twenty_five_notes):
        page1 = ids(client.get("/notes", query_string={"page": 1, "page_size": 10}))
        page2 = ids(client.get("/notes", query_string={"page": 2, "page_size": 10}))

        assert not set(page1) & set(page2)

    def test_pagination_counts_only_search_matches(self, client, create_note, twenty_five_notes):
        create_note(title="needle")

        response = client.get("/notes", query_string={"q": "needle"})

        assert json.loads(response.headers["X-Pagination"])["total"] == 1

    @pytest.mark.parametrize(
        "params", [{"page": 0}, {"page_size": 0}, {"page_size": 101}, {"page": "abc"}]
    )
    def test_invalid_pagination_returns_422(self, client, params):
        assert client.get("/notes", query_string=params).status_code == 422
