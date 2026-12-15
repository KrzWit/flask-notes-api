from openapi_spec_validator import validate


def test_openapi_spec_is_valid(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    validate(response.json)


def test_openapi_documents_every_endpoint(client):
    paths = client.get("/openapi.json").json["paths"]

    assert set(paths["/notes"]) >= {"get", "post"}
    assert set(paths["/notes/{note_id}"]) >= {"get", "put", "patch", "delete"}
    assert "/health" in paths


def test_swagger_ui_is_served(client):
    response = client.get("/docs")

    assert response.status_code == 200
    assert b"swagger-ui" in response.data
