"""Local G2 generation and example retrieval API."""

from fastapi import APIRouter, Query, Request
from fastapi.responses import StreamingResponse

from ..schemas.g2 import G2ExampleResult, G2ExampleSearchResponse, G2GenerateRequest
from ..services.g2 import generate_g2_events
from ..services.g2_retrieval import search_g2_examples
from .responses import sse_response

router = APIRouter(prefix="/api/g2", tags=["G2"])


@router.post("/generate")
async def generate_chart(payload: G2GenerateRequest, request: Request) -> StreamingResponse:
    """Generate validated options through a POST EventSource response."""
    settings = request.app.state.settings
    return sse_response(generate_g2_events(payload.prompt, request.app.state.openai, settings), 0)


@router.get("/examples", response_model=G2ExampleSearchResponse)
async def search_examples(
    q: str = Query(min_length=1, max_length=500),
    limit: int = Query(default=5, ge=1, le=20),
    category: str | None = None,
) -> G2ExampleSearchResponse:
    """Search bundled JSON-safe dac.G2 examples without a network request."""
    results = search_g2_examples(q, limit, category)
    validated_results = [G2ExampleResult.model_validate(result) for result in results]
    return G2ExampleSearchResponse(query=q, count=len(validated_results), results=validated_results)


__all__ = ["router"]
