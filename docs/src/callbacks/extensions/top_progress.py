"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, ctx


def register_callbacks(app):
    @app.callback(
        Output("top-progress-basic-target", "spinning"),
        Input("top-progress-start", "n_clicks"),
        Input("top-progress-finish", "n_clicks"),
        prevent_initial_call=True,
    )
    def control_top_progress(_, __):
        return ctx.triggered_id == "top-progress-start"

    app.callback(
        Output("top-progress-custom-target", "spinning"),
        Input("top-progress-custom-toggle", "n_clicks"),
        prevent_initial_call=True,
    )(lambda n_clicks: bool(n_clicks % 2))
