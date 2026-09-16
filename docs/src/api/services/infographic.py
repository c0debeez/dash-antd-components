"""Server-side OpenAI integration for the Infographic documentation example."""

import logging
from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from dash_antd_components.prompts import infographic

from ...config import Settings
from .llm import LLM_ERROR_EVENT, openai_error_message
from .sse import sse_event

LOGGER = logging.getLogger(__name__)


async def generate_infographic_events(
    user_prompt: str,
    client: AsyncOpenAI | None,
    settings: Settings,
) -> AsyncIterator[str]:
    """Stream generated Infographic syntax as server-sent events."""
    index = 0
    try:
        if client is None:
            raise RuntimeError("OPENAI_API_KEY is not configured")
        if not settings.openai_model:
            raise RuntimeError("OPENAI_MODEL is not configured")
        if settings.openai_model.startswith("="):
            raise ValueError("OPENAI_MODEL 配置无效：模型名称不能以 '=' 开头。")

        stream = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": infographic.system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            stream=True,
        )

        async for event in stream:
            chunk = event.choices[0].delta.content or ""
            if chunk:
                yield sse_event(index, chunk)
                index += 1
    except Exception as error:
        LOGGER.exception("OpenAI infographic stream failed")
        yield sse_event(index, openai_error_message(error, settings), event=LLM_ERROR_EVENT)


__all__ = ["LLM_ERROR_EVENT", "generate_infographic_events"]
