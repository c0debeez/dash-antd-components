"""Dash registration for the FastAPI documentation application."""

from typing import Any, cast

from dash import Dash
from dash.backends._fastapi import reset_current_request, set_current_request
from dash_startup_loading_plugin import setup
from fastapi import FastAPI, Request

from ..config import ASSETS_PATH
from ..layouts.app import configure_dash, handle_callback_error
from ..mcp import configure_docs_mcp

configure_docs_mcp()


def init_dash(app: FastAPI) -> None:
    """Create and bind one Dash application to a FastAPI instance."""

    setup(background="#f5f5f5", dark_background="#111825")

    @app.middleware("http")
    async def provide_dash_request_context(request: Request, call_next):
        # Dash 4.4 does not include its MCP path in DashMiddleware's path filter.
        token = set_current_request(request)
        try:
            if request.method == "POST" and request.url.path.endswith("/_mcp"):
                request.state.json_body = await request.json()
            return await call_next(request)
        finally:
            reset_current_request(token)

    dash_app = Dash(
        __name__,
        server=cast(Any, app),
        backend="fastapi",
        assets_folder=str(ASSETS_PATH),
        assets_ignore=r"^bundle\.js$",
        external_scripts=["/assets/js/bundle.js"],
        enable_mcp=True,
        update_title="",
        suppress_callback_exceptions=True,
        title="Dash Ant Design 组件文档",
        on_error=handle_callback_error,
    )
    configure_dash(dash_app)
    app.state.dash = dash_app


__all__ = ["init_dash"]
