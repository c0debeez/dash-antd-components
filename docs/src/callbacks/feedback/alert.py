"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, ctx

from ...layouts.feedback.alert.layout import boundary_content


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

    @app.callback(
        Output("alert-boundary-host", "children"),
        Input("alert-boundary-trigger", "n_clicks"),
        Input("alert-boundary-reset", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_error_boundary(trigger_clicks, reset_clicks):
        revision = (trigger_clicks or 0) + (reset_clicks or 0)
        return boundary_content(fail=ctx.triggered_id == "alert-boundary-trigger", revision=revision)
