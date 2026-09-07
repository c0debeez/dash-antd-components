"""Local G2 example retrieval API."""

import logging

from fastapi import APIRouter, HTTPException, Query, Request
from openai import APITimeoutError

from ...extensions.init_openai import get_openai_client
from ..schemas.g2 import G2ExampleResult, G2ExampleSearchResponse, G2GenerateRequest, G2GenerateResponse
from ..services.g2 import generate_g2_options
from ..services.g2_retrieval import search_g2_examples

router = APIRouter(prefix="/api/g2", tags=["G2"])
LOGGER = logging.getLogger(__name__)


@router.post("/generate", response_model=G2GenerateResponse)
async def generate_chart(payload: G2GenerateRequest, request: Request) -> G2GenerateResponse:
    """Generate validated options without exposing provider credentials to Dash."""
    settings = request.app.state.settings
    if request.app.state.openai is None or not settings.openai_model:
        raise HTTPException(status_code=503, detail="Chart generation is not configured.")
    try:
        options = await generate_g2_options(payload.prompt, get_openai_client(request.app), settings)
        return G2GenerateResponse(options=options)
    except APITimeoutError as error:
        raise HTTPException(status_code=504, detail="Chart generation timed out.") from error
    except Exception as error:
        LOGGER.exception("OpenAI failed to generate G2 options")
        raise HTTPException(status_code=502, detail="Chart generation failed.") from error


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
