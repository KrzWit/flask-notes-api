"""Flask Notes API: a small, production-shaped REST API for notes."""

from typing import Any

from flask import Flask

from .config import Config
from .extensions import api, db
from .health import blp as health_blp
from .routes import blp as notes_blp

__version__ = "2.0.0"


def create_app(overrides: dict[str, Any] | None = None) -> Flask:
    """Application factory.

    ``overrides`` lets tests (or scripts) replace any config value,
    e.g. ``create_app({"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})``.
    """
    app = Flask(__name__)
    app.json.sort_keys = False  # keep fields in schema order
    app.config.from_object(Config())
    app.config["API_VERSION"] = __version__
    if overrides:
        app.config.from_mapping(overrides)

    db.init_app(app)
    api.init_app(app)
    api.register_blueprint(health_blp)
    api.register_blueprint(notes_blp)

    @app.get("/")
    def index() -> dict[str, str]:
        return {
            "name": app.config["API_TITLE"],
            "version": __version__,
            "docs": "/docs",
            "openapi": "/openapi.json",
        }

    with app.app_context():
        db.create_all()

    return app
