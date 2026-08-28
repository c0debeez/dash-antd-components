"""Server-sent event encoding services."""


def sse_event(event_id: int, chunk: str) -> str:
    """Encode a text chunk as a server-sent event."""
    data = "\n".join(f"data: {line}" for line in chunk.split("\n"))
    return f"id: {event_id}\n{data}\n\n"
