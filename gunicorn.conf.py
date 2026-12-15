"""Gunicorn settings, overridable through environment variables."""

import os

bind = f"0.0.0.0:{os.environ.get('PORT', '8000')}"
# SQLite allows a single writer, so default to one process with threads.
# With a server database (DATABASE_URL=postgresql://...) raise WEB_CONCURRENCY.
workers = int(os.environ.get("WEB_CONCURRENCY", "1"))
threads = int(os.environ.get("GUNICORN_THREADS", "4"))
worker_class = "gthread"
timeout = 30
accesslog = "-"
errorlog = "-"
loglevel = os.environ.get("LOG_LEVEL", "info")
