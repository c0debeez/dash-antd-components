"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(
        Output("popover-controlled", "open"),
        Input("popover-controlled-close", "n_clicks"),
        prevent_initial_call=True,
    )
    def close_popover(_):
        return False

    @app.callback(Output("popover-state-output", "code"), Input("popover-state", "open"))
    def show_popover_state(opened):
        return f"open={opened!r}"
