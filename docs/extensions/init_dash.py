"""Dash extension registration."""

from dash import Dash
from flask import Flask

from ..app import _handle_callback_error, configure_dash
from ..mcp import configure_docs_mcp
from ..paths import ASSETS_PATH, is_local_component_import

configure_docs_mcp()

dash_app = Dash(
    __name__,
    server=False,
    assets_folder=str(ASSETS_PATH),
    enable_mcp=True,
    update_title="",
    suppress_callback_exceptions=True,
    title="Dash Ant Design 组件文档",
    on_error=_handle_callback_error,
    compress=True,
    serve_locally=is_local_component_import(),
)
configure_dash(dash_app)


def init_dash(app: Flask) -> None:
    """Bind the shared Dash documentation application to Flask."""
    dash_app.init_app(app)
    app.extensions["dash"] = dash_app
