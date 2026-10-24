"""Shared ASGI response helpers for streaming API modules."""

import asyncio
from collections.abc import AsyncIterable, AsyncIterator, Iterable

from fastapi.responses import StreamingResponse

SSE_HEADERS = {
    "Content-Type": "text/event-stream; charset=utf-8",
    "Cache-Control": "no-cache, no-transform",
    "X-Accel-Buffering": "no",
}


class EventStreamResponse(StreamingResponse):
    """Declare the actual streaming media type in generated OpenAPI documents."""

    media_type = "text/event-stream"


SSE_RESPONSE_HEADERS = {
    "Cache-Control": {
        "description": "Disables response caching and proxy transformations.",
        "required": True,
        "schema": {"type": "string", "const": SSE_HEADERS["Cache-Control"]},
    },
    "X-Accel-Buffering": {
        "description": "Disables reverse-proxy buffering for incremental events.",
        "required": True,
        "schema": {"type": "string", "const": "no"},
    },
}


def sse_response(events: Iterable[str] | AsyncIterable[str], delay: float) -> StreamingResponse:
    """Stream encoded server-sent events with the required proxy headers."""

    async def generate() -> AsyncIterator[str]:
        if isinstance(events, AsyncIterable):
            async for event in events:
                yield event
                if delay:
                    await asyncio.sleep(delay)
            return

        for event in events:
            yield event
            if delay:
                await asyncio.sleep(delay)

    return EventStreamResponse(generate(), media_type="text/event-stream", headers=SSE_HEADERS)
