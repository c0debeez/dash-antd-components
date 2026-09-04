"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(
        Output("breadcrumb-click-output", "children"),
        Input("breadcrumb-click-demo", "activeKey"),
        Input("breadcrumb-click-demo", "n_clicks"),
    )
    def show_clicked_breadcrumb(active_key, count):
        if not active_key:
            return "尚未点击"
        return f"activeKey={active_key}, n_clicks={count}"
