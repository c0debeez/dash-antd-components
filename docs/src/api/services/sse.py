"""Server-sent event encoding services."""


def sse_event(event_id: int, chunk: str, event: str | None = None) -> str:
    """Encode a text chunk as a server-sent event."""
    data = "\n".join(f"data: {line}" for line in chunk.split("\n"))
    event_line = f"event: {event}\n" if event else ""
    return f"id: {event_id}\n{event_line}{data}\n\n"
