"""Request schemas for interactive example endpoints."""

from marshmallow import Schema, fields


class EventSourcePostSchema(Schema):
    """Payload accepted by the POST EventSource example."""

    message = fields.String(load_default="POST SSE")
