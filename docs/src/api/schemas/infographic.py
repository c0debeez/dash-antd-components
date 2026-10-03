"""Schemas for the prerecorded Infographic demo stream."""

from typing import Annotated

from pydantic import BaseModel, StringConstraints


class InfographicGenerateRequest(BaseModel):
    prompt: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=8000)]


__all__ = ["InfographicGenerateRequest"]
