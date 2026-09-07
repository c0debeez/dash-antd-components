"""Schemas for local G2 example retrieval."""

from typing import Annotated, Any

from pydantic import BaseModel, Field, StringConstraints


class G2GenerateRequest(BaseModel):
    prompt: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


class G2GenerateResponse(BaseModel):
    options: dict[str, Any]


class G2ExampleResult(BaseModel):
    """One locally ranked JSON-safe dac.G2 example."""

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


class G2ExampleSearchResponse(BaseModel):
    """Response returned by the local G2 retrieval endpoint."""

    query: str
    count: int = Field(ge=0)
    results: list[G2ExampleResult]


__all__ = ["G2ExampleResult", "G2ExampleSearchResponse", "G2GenerateRequest", "G2GenerateResponse"]
