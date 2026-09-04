"""Local G2 example retrieval API."""

from fastapi import APIRouter, Query

from ..schemas.g2 import G2ExampleResult, G2ExampleSearchResponse
from ..services.g2_retrieval import search_g2_examples

router = APIRouter(prefix="/api/g2", tags=["G2"])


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
