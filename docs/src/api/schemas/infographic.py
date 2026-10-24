"""Schemas for the prerecorded Infographic demo stream."""

from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

from ...utils.demo_prompts import INFOGRAPHIC_LLM_PROMPT, INFOGRAPHIC_LLM_PROMPT_EN


class InfographicGenerateRequest(BaseModel):
    """Request for a prerecorded infographic demonstration."""

    prompt: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=8000)] = Field(
        description="A predefined prompt from the Infographic demonstration.",
        examples=[INFOGRAPHIC_LLM_PROMPT, INFOGRAPHIC_LLM_PROMPT_EN],
    )


__all__ = ["InfographicGenerateRequest"]
