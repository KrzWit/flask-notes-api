import os
from typing import Any, ClassVar


class Config:
    """Runtime configuration, read from environment variables."""

    def __init__(self) -> None:
        # Relative SQLite paths are resolved inside Flask's instance folder.
        self.SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///notes.db")

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # OpenAPI / Swagger UI (flask-smorest)
    API_TITLE = "Flask Notes API"
    OPENAPI_VERSION = "3.0.3"
    OPENAPI_URL_PREFIX = "/"
    OPENAPI_JSON_PATH = "openapi.json"
    OPENAPI_SWAGGER_UI_PATH = "/docs"
    OPENAPI_SWAGGER_UI_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    API_SPEC_OPTIONS: ClassVar[dict[str, Any]] = {
        "info": {
            "description": "CRUD API for notes with search, sorting and pagination.",
            "license": {"name": "MIT"},
        }
    }
