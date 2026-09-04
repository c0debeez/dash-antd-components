"""FastAPI route for the OpenAI-backed Infographic stream."""

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import StreamingResponse

from ...config import Settings
from ...extensions.init_openai import get_openai_client
from ..services.infographic import generate_infographic_events
from .responses import sse_response

router = APIRouter(tags=["infographic"])


@router.get("/infographic-llm-sse")
async def infographic_llm_stream(request: Request, prompt: str = Query(default="")) -> StreamingResponse:
    """Stream OpenAI-generated Infographic syntax."""
    prompt = prompt.strip()
    if not prompt:
        raise HTTPException(status_code=400, detail="The prompt query parameter is required.")
    settings: Settings = request.app.state.settings
    return sse_response(generate_infographic_events(prompt, get_openai_client(request.app), settings), 0)


__all__ = ["router"]
