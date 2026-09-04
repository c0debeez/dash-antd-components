"""Shared ASGI response helpers for streaming API modules."""

import asyncio
from collections.abc import AsyncIterable, AsyncIterator, Iterable

from fastapi.responses import StreamingResponse

SSE_HEADERS = {
    "Content-Type": "text/event-stream; charset=utf-8",
    "Cache-Control": "no-cache, no-transform",
    "X-Accel-Buffering": "no",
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

    return StreamingResponse(generate(), media_type="text/event-stream", headers=SSE_HEADERS)
