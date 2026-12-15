from datetime import UTC, datetime
from typing import Any

from marshmallow import Schema, ValidationError, fields, pre_load, validate, validates_schema

from .models import CONTENT_MAX_LENGTH, TITLE_MAX_LENGTH

SORT_FIELDS = ("created_at", "updated_at", "title")


class UTCDateTime(fields.DateTime):
    """Always serialize as ISO 8601 UTC with a trailing ``Z``.

    SQLite drops timezone info, so naive values are treated as UTC.
    """

    def _serialize(self, value: datetime | None, attr: Any, obj: Any, **kwargs: Any) -> str | None:
        if value is None:
            return None
        if value.tzinfo is None:
            value = value.replace(tzinfo=UTC)
        return value.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _title(required: bool) -> fields.Str:
    return fields.Str(
        required=required,
        validate=validate.Length(min=1, max=TITLE_MAX_LENGTH),
        metadata={"example": "Shopping list"},
    )


def _content(required: bool) -> fields.Str:
    return fields.Str(
        required=required,
        validate=validate.Length(min=1, max=CONTENT_MAX_LENGTH),
        metadata={"example": "Milk, eggs, coffee"},
    )


class _StripMixin:
    @pre_load
    def strip_strings(self, data: Any, **kwargs: Any) -> Any:
        if isinstance(data, dict):
            return {k: v.strip() if isinstance(v, str) else v for k, v in data.items()}
        return data


class NoteSchema(_StripMixin, Schema):
    id = fields.Int(dump_only=True, metadata={"example": 1})
    title = _title(required=True)
    content = _content(required=True)
    created_at = UTCDateTime(dump_only=True)
    updated_at = UTCDateTime(dump_only=True)


class NotePatchSchema(_StripMixin, Schema):
    title = _title(required=False)
    content = _content(required=False)

    @validates_schema
    def require_one_field(self, data: dict[str, Any], **kwargs: Any) -> None:
        if not data:
            raise ValidationError("Provide at least one of: title, content.")


class NoteQuerySchema(Schema):
    q = fields.Str(metadata={"description": "Case-insensitive search in title and content."})
    sort = fields.Str(load_default="created_at", validate=validate.OneOf(SORT_FIELDS))
    order = fields.Str(load_default="desc", validate=validate.OneOf(("asc", "desc")))


class HealthSchema(Schema):
    status = fields.Str(metadata={"example": "ok"})
    database = fields.Str(metadata={"example": "ok"})
