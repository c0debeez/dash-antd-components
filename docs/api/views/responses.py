"""Shared response helpers for streaming API modules."""

import time
from collections.abc import Iterable, Iterator

from flask import Response

SSE_HEADERS = {
    "Content-Type": "text/event-stream; charset=utf-8",
    "Cache-Control": "no-cache, no-transform",
    "X-Accel-Buffering": "no",
}


def sse_response(events: Iterable[str], delay: float) -> Response:
    """Stream encoded server-sent events with the required proxy headers."""

    def generate() -> Iterator[str]:
        for event in events:
            yield event
            time.sleep(delay)

    return Response(generate(), headers=SSE_HEADERS)
