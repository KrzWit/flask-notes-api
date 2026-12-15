from flask_smorest import Blueprint, abort
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from .extensions import db
from .schemas import HealthSchema

blp = Blueprint("health", __name__, description="Liveness and readiness")


@blp.route("/health")
@blp.response(200, HealthSchema)
@blp.alt_response(503, response="SERVICE_UNAVAILABLE")
def health() -> dict[str, str]:
    """Report service and database status (used by Docker HEALTHCHECK and CI)."""
    try:
        db.session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        abort(503, message="Database unavailable.")
    return {"status": "ok", "database": "ok"}
