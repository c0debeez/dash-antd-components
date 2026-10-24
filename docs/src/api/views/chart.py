"""Prerecorded Chart generation API."""

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from ..schemas.chart import ChartGenerateRequest
from ..services.chart import generate_chart_events
from .responses import EventStreamResponse, sse_response

router = APIRouter(prefix="/api/chart", tags=["Chart"])


@router.post("/generate", response_class=EventStreamResponse)
async def generate_chart(payload: ChartGenerateRequest) -> StreamingResponse:
    """Replay validated demo options through a POST EventSource response."""
    return sse_response(generate_chart_events(payload.prompt), 0)


__all__ = ["router"]
