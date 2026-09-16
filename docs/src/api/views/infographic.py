"""FastAPI route for the OpenAI-backed Infographic stream."""

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from ...config import Settings
from ..schemas.infographic import InfographicGenerateRequest
from ..services.infographic import generate_infographic_events
from .responses import sse_response

router = APIRouter(tags=["infographic"])


@router.post("/infographic-llm-sse")
async def infographic_llm_stream(payload: InfographicGenerateRequest, request: Request) -> StreamingResponse:
    """Stream OpenAI-generated Infographic syntax."""
    settings: Settings = request.app.state.settings
    return sse_response(generate_infographic_events(payload.prompt, request.app.state.openai, settings), 0)


__all__ = ["router"]
