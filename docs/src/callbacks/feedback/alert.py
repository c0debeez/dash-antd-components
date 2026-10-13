"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(
        Output("alert-closable-output", "code"),
        Input("alert-closable", "n_close"),
        Input("alert-closable", "n_after_close"),
    )
    def show_alert_close_state(n_close, n_after_close):
        return f"n_close={n_close}\nn_after_close={n_after_close}"

    @app.callback(
        Output("alert-state-output", "code"),
        Input("alert-state", "n_close"),
        Input("alert-state", "n_after_close"),
    )
    def show_alert_state(n_close, n_after_close):
        return f"n_close={n_close}\nn_after_close={n_after_close}"
