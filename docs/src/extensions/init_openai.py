"""OpenAI client lifecycle helpers."""

from fastapi import FastAPI
from openai import AsyncOpenAI

from ..config import Settings


def create_openai_client(settings: Settings) -> AsyncOpenAI | None:
    """Create one async client for the lifetime of an ASGI application."""
    if not settings.openai_api_key:
        return None
    return AsyncOpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url)


def get_openai_client(app: FastAPI) -> AsyncOpenAI:
    """Return the initialized client or report missing server configuration."""
    client = app.state.openai
    if client is None:
        raise RuntimeError("OPENAI_API_KEY is not configured")
    return client


async def close_openai_client(client: AsyncOpenAI | None) -> None:
    """Close the shared HTTP connection pool during ASGI shutdown."""
    if client is not None:
        await client.close()


__all__ = ["close_openai_client", "create_openai_client", "get_openai_client"]
