"""Schemas for local G2 example retrieval."""

from typing import Annotated, Any

from pydantic import BaseModel, Field, StringConstraints


class ChartGenerateRequest(BaseModel):
    prompt: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


class ChartExampleResult(BaseModel):
    """One locally ranked JSON-safe dac.Chart example."""

    id: str
    sourceId: str
    sourcePath: str
    title: str
    description: str
    category: str
    tags: list[str]
    useCases: list[str]
    retrieveQueries: list[str]
    options: dict[str, Any]
    score: float


class ChartExampleSearchResponse(BaseModel):
    """Response returned by the local G2 retrieval endpoint."""

    query: str
    count: int = Field(ge=0)
    results: list[ChartExampleResult]


__all__ = ["ChartExampleResult", "ChartExampleSearchResponse", "ChartGenerateRequest"]
