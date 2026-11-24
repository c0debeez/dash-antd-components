"""Native FastAPI server-sent event payloads."""

from fastapi.sse import ServerSentEvent


def sse_event(event_id: int, chunk: str, event: str | None = None) -> ServerSentEvent:
    """Keep text unquoted while preserving event IDs and optional names."""
    return ServerSentEvent(id=str(event_id), event=event, raw_data=chunk)
