"""Dash registration for the FastAPI documentation application."""

from typing import Any, cast

from dash import Dash
from dash.backends._fastapi import reset_current_request, set_current_request
from dash_startup_loading_plugin import get_config as get_startup_loading_config
from dash_startup_loading_plugin import setup as setup_startup_loading
from fastapi import FastAPI, Request

from ..config import ASSETS_PATH
from ..layouts.app import configure_dash, handle_callback_error
from ..mcp import configure_docs_mcp

configure_docs_mcp()


def init_dash(app: FastAPI) -> None:
    """Create and bind one Dash application to a FastAPI instance."""

    if hasattr(get_startup_loading_config(), "background"):
        cast(Any, setup_startup_loading)(
            background="#f5f5f5", dark_background="#040609"
        )

    @app.middleware("http")
    async def dash_request_context(request: Request, call_next):
        token = set_current_request(request)
        try:
            if request.method == "POST" and request.url.path.endswith("/_mcp"):
                request.state.json_body = await request.json()
            return await call_next(request)
        finally:
            reset_current_request(token)

    dash_app = Dash(
        __name__,
        server=app,  # type:ignore
        backend="fastapi",
        assets_folder=str(ASSETS_PATH),
        enable_mcp=True,
        update_title="",
        suppress_callback_exceptions=True,
        title="Dash Antd Components 组件文档",
        on_error=handle_callback_error,
    )
    configure_dash(dash_app)
    # Complete Dash's asset scan before concurrent first-page requests arrive.
    dash_app._setup_server()
    app.state.dash = dash_app
    app.extensions = {"dash": dash_app}  # type: ignore[attr-defined]


__all__ = ["init_dash"]
