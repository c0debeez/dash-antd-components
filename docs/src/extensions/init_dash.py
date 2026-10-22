"""Dash registration for the FastAPI documentation application."""

import json
from functools import wraps
from importlib.util import find_spec
from typing import Any

from dash import Dash
from dash.backends._fastapi import reset_current_request, set_current_request
from dash_splash_plugin import setup
from fastapi import FastAPI, Request

from ..config import ASSETS_PATH
from ..layouts.app import configure_dash, handle_callback_error
from ..mcp import configure_docs_mcp
from ..utils.theme import DOCS_DARK_THEME, DOCS_LIGHT_THEME

configure_docs_mcp()


def fix_devtools_plus_callback_metadata() -> None:
    """Serialize Dash component values in the 0.1.4 callback metadata route."""

    from dash._utils import to_json
    from dash_devtools_plus import plugin

    original = plugin._callback_metadata
    if getattr(original, "_docs_json_safe", False):
        return

    @wraps(original)
    def json_safe_callback_metadata(dash_app: Dash) -> list[dict[str, Any]]:
        return json.loads(to_json(original(dash_app)))

    json_safe_callback_metadata._docs_json_safe = True  # type: ignore[attr-defined]
    plugin._callback_metadata = json_safe_callback_metadata


def init_dash(app: FastAPI) -> None:
    """Create and bind one Dash application to a FastAPI instance."""

    setup(
        background=DOCS_LIGHT_THEME["token"]["colorBgLayout"],
        dark_background=DOCS_DARK_THEME["token"]["colorBgLayout"],
        loader="antd",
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
    if app.state.settings.dev_tools:
        if find_spec("dash_devtools_plus") is not None:
            fix_devtools_plus_callback_metadata()
        dash_app.enable_dev_tools(debug=True, dev_tools_ui=True, first_run=False)
    # Complete Dash's asset scan before concurrent first-page requests arrive.
    dash_app._setup_server()
    app.state.dash = dash_app
    app.extensions = {"dash": dash_app}  # type: ignore[attr-defined]


__all__ = ["init_dash"]
