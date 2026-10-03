"""Prerecorded Infographic syntax for the documentation example."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

from .llm import LLM_ERROR_EVENT
from .llm_fixtures import prerecorded_response
from .sse import sse_event


async def generate_infographic_events(
    user_prompt: str,
) -> AsyncIterator[str]:
    """Replay Infographic syntax in small server-sent chunks."""
    try:
        syntax = prerecorded_response("infographic", user_prompt)
    except (KeyError, ValueError):
        yield sse_event(0, "This demo only supports its predefined prompts.", event=LLM_ERROR_EVENT)
        return

    syntax = syntax.removeprefix("```infographic\n").removesuffix("\n```")
    for index, line in enumerate(syntax.splitlines(keepends=True)):
        yield sse_event(index, line)
        await asyncio.sleep(0.03)


__all__ = ["LLM_ERROR_EVENT", "generate_infographic_events"]
