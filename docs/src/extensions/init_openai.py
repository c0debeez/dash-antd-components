"""OpenAI client creation for offline demo-fixture generation."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from openai import AsyncOpenAI

from ..config import Settings


def create_openai_client(settings: Settings) -> AsyncOpenAI | None:
    """Create a client only when refreshing prerecorded demo results."""
    if not settings.openai_api_key:
        return None
    from openai import AsyncOpenAI

    return AsyncOpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url)


__all__ = ["create_openai_client"]
