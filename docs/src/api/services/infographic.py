"""Server-side OpenAI integration for the Infographic documentation example."""

from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from dash_antd_components.prompts import infographic

from ...config import Settings
from .sse import sse_event


async def generate_infographic_events(
    user_prompt: str,
    client: AsyncOpenAI | None,
    settings: Settings,
) -> AsyncIterator[str]:
    """Stream generated Infographic syntax as server-sent events."""
    if client is None:
        raise RuntimeError("OPENAI_API_KEY is not configured")
    if not settings.openai_model:
        raise RuntimeError("OPENAI_MODEL is not configured")
    stream = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": infographic.system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        stream=True,
    )

    index = 0
    async for event in stream:
        chunk = event.choices[0].delta.content or ""
        if chunk:
            yield sse_event(index, chunk)
            index += 1


__all__ = ["generate_infographic_events"]
