"""Local G2 generation and example retrieval API."""

from fastapi import APIRouter, Query, Request
from fastapi.responses import StreamingResponse

from ..schemas.chart import ChartExampleResult, ChartExampleSearchResponse, ChartGenerateRequest
from ..services.chart import generate_chart_events
from ..services.chart_retrieval import search_chart_examples
from .responses import sse_response

router = APIRouter(prefix="/api/chart", tags=["Chart"])


@router.post("/generate")
async def generate_chart(payload: ChartGenerateRequest, request: Request) -> StreamingResponse:
    """Generate validated options through a POST EventSource response."""
    settings = request.app.state.settings
    return sse_response(generate_chart_events(payload.prompt, request.app.state.openai, settings), 0)


@router.get("/examples", response_model=ChartExampleSearchResponse)
async def search_examples(
    q: str = Query(min_length=1, max_length=500),
    limit: int = Query(default=5, ge=1, le=20),
    category: str | None = None,
) -> ChartExampleSearchResponse:
    """Search bundled JSON-safe dac.Chart examples without a network request."""
    results = search_chart_examples(q, limit, category)
    validated_results = [ChartExampleResult.model_validate(result) for result in results]
    return ChartExampleSearchResponse(query=q, count=len(validated_results), results=validated_results)


__all__ = ["router"]
