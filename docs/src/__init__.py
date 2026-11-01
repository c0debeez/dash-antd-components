"""Documentation FastAPI application factory."""

from collections.abc import AsyncGenerator, Mapping
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from loguru import logger
from redis.asyncio import Redis

from .config import Settings, load_settings
from .extensions.compression import DashCompressionMiddleware
from .extensions.document_routes import DocumentRoutingMiddleware
from .extensions.domain_verification import register_domain_verification
from .extensions.init_api_client import create_api_client
from .extensions.init_logging import RequestLoggingMiddleware, configure_logging, finish_logging
from .extensions.seo import localized_page_paths, register_seo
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
                request_logging = getattr(app.state, "request_logging", None)
                if request_logging is not None:
                    request_logging.flush_metadata_summary()
                logger.info("Documentation application stopped")
                await logger.complete()
                # Uvicorn replays captured exit signals after lifespan returns.
                finish_logging(settings)

    app = FastAPI(
        title=settings.api_title,
        version=settings.api_version,
        docs_url=None,
        openapi_url=None,
        redoc_url=None,
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.redis = None
    app.state.api_client = None

    from .api import register_api
    from .api.openapi import register_openapi
    from .extensions import register_extensions
    from .layouts.registry import demo_pages
    from .utils.catalog import PAGES_BY_KEY

    register_api(app)
    register_seo(app)
    register_domain_verification(app)
    if settings.dev_tools:
        register_openapi(app)
    register_extensions(app)
    app.add_middleware(DashCompressionMiddleware)
    prefix = app.state.dash.config.routes_pathname_prefix.rstrip("/")
    page_paths = frozenset(
        [prefix or "/", f"{prefix}/components"]
        + ([f"{prefix}/docs"] if settings.dev_tools else [])
        + [f"{prefix}/components/{key}" for key in PAGES_BY_KEY]
        + [f"{prefix}/examples/{key}" for key in demo_pages()]
    )
    page_paths = localized_page_paths(page_paths, prefix)
    app.add_middleware(DocumentRoutingMiddleware, page_paths=page_paths, route_prefix=prefix)
    app.add_middleware(
        RequestLoggingMiddleware,
        access_log=settings.access_log,
        slow_request_ms=settings.access_log_slow_ms,
        route_prefix=prefix,
        page_paths=page_paths,
        callbacks=app.state.dash.callback_map,
        slow_thresholds={
            "page": settings.access_log_page_slow_ms,
            "callback": settings.access_log_callback_slow_ms,
            "api": settings.access_log_api_slow_ms,
        },
        metadata_summary_seconds=settings.access_log_metadata_summary_seconds,
        owner_state=app.state,
        routes=app.routes,
    )
    return app


def asgi_app(app: FastAPI):
    """Return the Socket.IO wrapper that forwards HTTP traffic to FastAPI."""
    return app.state.asgi


__all__ = ["Settings", "asgi_app", "create_app"]
