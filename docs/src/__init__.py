"""Documentation FastAPI application factory."""

from collections.abc import AsyncGenerator, Mapping
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from loguru import logger
from redis.asyncio import Redis

from .config import Settings, load_settings
from .extensions.compression import DashCompressionMiddleware
from .extensions.init_api_client import create_api_client
from .extensions.init_logging import RequestLoggingMiddleware, configure_logging, finish_logging
from .utils.api import API


def create_app(config: Mapping[str, Any] | None = None) -> FastAPI:
    """Create and configure the documentation FastAPI application."""
    settings = load_settings(config)
    configure_logging(settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
        # Preloaded worker processes need their own sinks after the fork.
        configure_logging(settings)
        app.state.redis = (
            Redis.from_url(settings.redis_url, decode_responses=True) if settings.redis_url and not settings.testing else None
        )
        try:
            async with create_api_client(app) as client:
                app.state.api_client = API(client)
                try:
                    logger.info("Documentation application started")
                    yield
                finally:
                    app.state.api_client = None
        finally:
            try:
                if app.state.redis is not None:
                    await app.state.redis.aclose()
            finally:
                logger.info("Documentation application stopped")
                await logger.complete()
                # Uvicorn replays captured exit signals after lifespan returns.
                finish_logging(settings)

    app = FastAPI(
        title=settings.api_title,
        version=settings.api_version,
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.redis = None
    app.state.api_client = None

    from .api import register_api
    from .extensions import register_extensions
    from .utils.catalog import PAGES_BY_KEY

    register_api(app)
    register_extensions(app)
    app.add_middleware(DashCompressionMiddleware)
    prefix = app.state.dash.config.routes_pathname_prefix.rstrip("/")
    app.add_middleware(
        RequestLoggingMiddleware,
        access_log=settings.access_log,
        slow_request_ms=settings.access_log_slow_ms,
        route_prefix=prefix,
        page_paths=frozenset(f"{prefix}/components/{key}" for key in PAGES_BY_KEY),
        callbacks=app.state.dash.callback_map,
    )
    return app


def asgi_app(app: FastAPI):
    """Return the Socket.IO wrapper that forwards HTTP traffic to FastAPI."""
    return app.state.asgi


__all__ = ["Settings", "asgi_app", "create_app"]
