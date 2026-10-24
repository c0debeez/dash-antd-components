"""Request schema for the prerecorded Chart demonstration."""

from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

from ...utils.demo_prompts import OPENAI_CHART_PROMPT, OPENAI_CHART_PROMPT_EN


class ChartGenerateRequest(BaseModel):
    """Request for a prerecorded chart demonstration."""

    prompt: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)] = Field(
        description="A predefined prompt from the Chart demonstration.",
        examples=[OPENAI_CHART_PROMPT, OPENAI_CHART_PROMPT_EN],
    )


__all__ = ["ChartGenerateRequest"]
