"""Manage the callback HTTP connection pool within the ASGI lifespan."""

from typing import cast

import httpx
from dash import Dash
from fastapi import FastAPI

from ..config import Settings
from ..utils.api import API


def create_api_client(app: FastAPI) -> httpx.AsyncClient:
    settings: Settings = app.state.settings
    return httpx.AsyncClient(
        base_url=str(settings.backend_api_url).rstrip("/") + "/"
        if settings.backend_api_url
        else "http://api.internal/",
        transport=None if settings.backend_api_url else httpx.ASGITransport(app=app, raise_app_exceptions=False),
        timeout=httpx.Timeout(settings.backend_api_timeout, connect=5.0, pool=5.0),
        limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
        trust_env=False,
    )


def get_api_client(app: Dash) -> API:
    client = cast(FastAPI, app.server).state.api_client
    if client is None:
        raise RuntimeError("The API client requires the ASGI lifespan to be running")
    return client
