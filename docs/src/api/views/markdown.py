"""FastAPI routes for streaming Markdown examples."""

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

from ..services.markdown import markdown_events, markdown_syntax_events
from .responses import sse_response

router = APIRouter(tags=["markdown"])


@router.get("/markdown-sse")
async def markdown_stream(locale: str = Query(default="zh-cn")) -> StreamingResponse:
    """Stream the localized Markdown example."""
    return sse_response(markdown_events(locale), 0.12)


@router.get("/markdown-syntax-sse")
async def markdown_syntax_stream(
    demo: str = Query(default="mixed"),
    locale: str = Query(default="zh-cn"),
) -> StreamingResponse:
    """Stream the selected incomplete-Markdown syntax example."""
    return sse_response(markdown_syntax_events(demo, locale), 0.06)


__all__ = ["router"]
