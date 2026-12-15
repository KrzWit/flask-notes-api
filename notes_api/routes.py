from typing import Any

from flask import url_for
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_smorest.pagination import PaginationParameters
from sqlalchemy import func, or_, select

from .extensions import db
from .models import Note
from .schemas import NotePatchSchema, NoteQuerySchema, NoteSchema

blp = Blueprint("notes", __name__, url_prefix="/notes", description="Operations on notes")


def _get_note_or_404(note_id: int) -> Note:
    note = db.session.get(Note, note_id)
    if note is None:
        abort(404, message=f"Note {note_id} not found.")
    return note


@blp.route("")
class Notes(MethodView):
    @blp.arguments(NoteQuerySchema, location="query")
    @blp.response(200, NoteSchema(many=True))
    @blp.paginate(page_size=20, max_page_size=100)
    def get(self, args: dict[str, Any], pagination_parameters: PaginationParameters) -> list[Note]:
        """List notes with optional search, sorting and pagination.

        Pagination metadata is returned in the `X-Pagination` response header.
        """
        stmt = select(Note)
        if q := (args.get("q") or "").strip().lower():
            stmt = stmt.where(
                or_(
                    func.lower(Note.title).contains(q, autoescape=True),
                    func.lower(Note.content).contains(q, autoescape=True),
                )
            )

        pagination_parameters.item_count = db.session.scalar(
            select(func.count()).select_from(stmt.subquery())
        )

        sort_column = (
            func.lower(Note.title) if args["sort"] == "title" else getattr(Note, args["sort"])
        )
        if args["order"] == "desc":
            stmt = stmt.order_by(sort_column.desc(), Note.id.desc())
        else:
            stmt = stmt.order_by(sort_column.asc(), Note.id.asc())

        stmt = stmt.offset(pagination_parameters.first_item).limit(pagination_parameters.page_size)
        return list(db.session.scalars(stmt))

    @blp.arguments(NoteSchema)
    @blp.response(201, NoteSchema)
    def post(self, data: dict[str, Any]) -> tuple[Note, dict[str, str]]:
        """Create a note."""
        note = Note(**data)
        db.session.add(note)
        db.session.commit()
        return note, {"Location": url_for("notes.NoteById", note_id=note.id)}


@blp.route("/<int:note_id>")
class NoteById(MethodView):
    @blp.response(200, NoteSchema)
    @blp.alt_response(404, response="NOT_FOUND")
    def get(self, note_id: int) -> Note:
        """Get a single note."""
        return _get_note_or_404(note_id)

    @blp.arguments(NoteSchema)
    @blp.response(200, NoteSchema)
    @blp.alt_response(404, response="NOT_FOUND")
    def put(self, data: dict[str, Any], note_id: int) -> Note:
        """Replace a note (both `title` and `content` are required)."""
        return self._update(note_id, data)

    @blp.arguments(NotePatchSchema)
    @blp.response(200, NoteSchema)
    @blp.alt_response(404, response="NOT_FOUND")
    def patch(self, data: dict[str, Any], note_id: int) -> Note:
        """Partially update a note."""
        return self._update(note_id, data)

    @blp.response(204)
    @blp.alt_response(404, response="NOT_FOUND")
    def delete(self, note_id: int) -> None:
        """Delete a note."""
        db.session.delete(_get_note_or_404(note_id))
        db.session.commit()

    @staticmethod
    def _update(note_id: int, data: dict[str, Any]) -> Note:
        note = _get_note_or_404(note_id)
        for field, value in data.items():
            setattr(note, field, value)
        db.session.commit()
        return note
