"""WSGI entry point: ``gunicorn wsgi:app``."""

from notes_api import create_app

app = create_app()
