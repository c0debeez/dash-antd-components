"""Documentation FastAPI application factory."""

from collections.abc import AsyncGenerator, Mapping
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from redis.asyncio import Redis

from .config import Settings, load_settings
from .extensions.init_api_client import create_api_client
from .extensions.init_openai import close_openai_client, create_openai_client
from .utils.api import API


def create_app(config: Mapping[str, Any] | None = None) -> FastAPI:
    """Create and configure the documentation FastAPI application."""
    settings = load_settings(config)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
        app.state.openai = create_openai_client(settings)
        app.state.redis = (
            Redis.from_url(settings.redis_url, decode_responses=True)
            if settings.redis_url and not settings.testing
            else None
        )
        try:
            async with create_api_client(app) as client:
                app.state.api_client = API(client)
                try:
                    yield
                finally:
                    app.state.api_client = None
        finally:
            await close_openai_client(app.state.openai)
            if app.state.redis is not None:
                await app.state.redis.aclose()

    app = FastAPI(
        title=settings.api_title,
        version=settings.api_version,
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.openai = None
    app.state.redis = None
    app.state.api_client = None

    from .api import register_api
    from .extensions import register_extensions

    register_api(app)
    register_extensions(app)
    return app


def asgi_app(app: FastAPI):
    """Return the Socket.IO wrapper that forwards HTTP traffic to FastAPI."""
    return app.state.asgi


__all__ = ["Settings", "asgi_app", "create_app"]
