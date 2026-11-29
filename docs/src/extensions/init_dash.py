"""Dash registration for the FastAPI documentation application."""

import os

from dash import LocalSharedStorage
from dash_splash_plugin import setup
from fastapi import FastAPI, Request

from ..config import ASSETS_PATH
from ..layouts.app import configure_dash, handle_callback_error
from ..mcp import configure_docs_mcp
from ..utils.theme import DOCS_DARK_THEME, DOCS_LIGHT_THEME
from .init_logging import redirect_logger
from .mcp_transport import DocsMCPTransport
from .seo import DocumentationDash

configure_docs_mcp()


def init_dash(app: FastAPI) -> None:
    """Create and bind one Dash application to a FastAPI instance."""

    setup(
        loader="antd:spin",
        background=DOCS_LIGHT_THEME.get("token", {})["colorBgLayout"],
        dark_background=DOCS_DARK_THEME.get("token", {})["colorBgLayout"],
    )

    dash_app = DocumentationDash(
        __name__,
        server=app,  # type:ignore
        backend="fastapi",
        shared_storage=LocalSharedStorage(),
        serve_locally=os.environ.get("VERCEL") != "1",
        assets_folder=str(ASSETS_PATH),
        assets_ignore=r"openapi\.(?:js|css)$" if not app.state.settings.dev_tools else "",
        enable_mcp=True,
        mcp_path="_mcp",
        update_title=None,
        suppress_callback_exceptions=True,
        title="Dash Antd Components 组件文档",
        on_error=handle_callback_error,
        add_log_handler=False,
    )
    redirect_logger(dash_app.logger)
    mcp_transport = DocsMCPTransport(f"{dash_app.config.routes_pathname_prefix}_mcp")

    @app.middleware("http")
    async def docs_mcp_transport(request: Request, call_next):
        return await mcp_transport(request, call_next)

    configure_dash(dash_app, dev_tools=app.state.settings.dev_tools)
    if app.state.settings.dev_tools:
        dash_app.enable_dev_tools(
            debug=True,
            dev_tools_ui=True,
            dev_tools_serve_dev_bundles=dash_app.config.serve_locally,
            first_run=False,
        )
    app.state.dash = dash_app
    app.extensions = {"dash": dash_app}  # type: ignore[attr-defined]


__all__ = ["init_dash"]
