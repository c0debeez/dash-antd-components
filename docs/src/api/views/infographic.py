"""FastAPI route for the prerecorded Infographic stream."""

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from ..schemas.infographic import InfographicGenerateRequest
from ..services.infographic import generate_infographic_events
from .responses import EventStreamResponse, sse_response

router = APIRouter(tags=["infographic"])


@router.post("/infographic-llm-sse", response_class=EventStreamResponse)
async def infographic_llm_stream(payload: InfographicGenerateRequest) -> StreamingResponse:
    """Replay Infographic syntax with the original streaming interaction."""
    return sse_response(generate_infographic_events(payload.prompt), 0)


__all__ = ["router"]
