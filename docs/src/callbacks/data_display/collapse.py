"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(Output("collapse-extra", "expandIconPlacement"), Input("collapse-extra-placement", "value"))
    def update_collapse_icon_placement(value):
        return value

    @app.callback(
        Output("collapse-state-output", "code"),
        Input("collapse-state", "activeKey"),
    )
    def show_collapse_state(active_key):
        return f"activeKey={active_key!r}"
