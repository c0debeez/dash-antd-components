"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, ctx


def register_callbacks(app):
    @app.callback(
        Output("loading-bar-basic-target", "spinning"),
        Input("loading-bar-start", "n_clicks"),
        Input("loading-bar-finish", "n_clicks"),
        prevent_initial_call=True,
    )
    def control_loading_bar(_, __):
        return ctx.triggered_id == "loading-bar-start"

    app.callback(
        Output("loading-bar-custom-target", "spinning"),
        Input("loading-bar-custom-toggle", "n_clicks"),
        prevent_initial_call=True,
    )(lambda n_clicks: bool(n_clicks % 2))
