"""FastAPI routes for streaming Markdown examples."""

import asyncio
from collections.abc import AsyncIterator

from fastapi import APIRouter, Query
from fastapi.sse import EventSourceResponse, ServerSentEvent

from ..services.markdown import markdown_events, markdown_syntax_events

router = APIRouter(tags=["markdown"])


@router.get("/markdown-sse", response_class=EventSourceResponse)
async def markdown_stream(
    locale: str = Query(default="zh-cn", description="Language of the streamed demonstration."),
) -> AsyncIterator[ServerSentEvent]:
    """Stream the localized Markdown example."""
    for event in markdown_events(locale):
        yield event
        await asyncio.sleep(0.12)


@router.get("/markdown-syntax-sse", response_class=EventSourceResponse)
async def markdown_syntax_stream(
    demo: str = Query(default="mixed", description="Identifier of the Markdown syntax demonstration."),
    locale: str = Query(default="zh-cn", description="Language of the streamed demonstration."),
) -> AsyncIterator[ServerSentEvent]:
    """Stream the selected incomplete-Markdown syntax example."""
    for event in markdown_syntax_events(demo, locale):
        yield event
        await asyncio.sleep(0.06)


__all__ = ["router"]
