"""Compress Dash JSON responses without buffering downloads or event streams."""

from starlette.middleware.gzip import DEFAULT_EXCLUDED_CONTENT_TYPES, GZipMiddleware
from starlette.types import ASGIApp, Receive, Scope, Send

DASH_JSON_ENDPOINTS = ("/_dash-layout", "/_dash-dependencies", "/_dash-update-component")


class DashCompressionMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        self.compressed = GZipMiddleware(
            app,
            minimum_size=1024,
            compresslevel=4,
            exclude_content_types=(*DEFAULT_EXCLUDED_CONTENT_TYPES, "application/x-ndjson"),
        )

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and scope["path"].endswith(DASH_JSON_ENDPOINTS):
            await self.compressed(scope, receive, send)
        else:
            await self.app(scope, receive, send)
