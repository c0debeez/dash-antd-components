"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(
        Output("statistic-timer-finish-output", "code"),
        Input("statistic-timer-finish", "n_finish"),
    )
    def show_timer_finish(n_finish):
        return f"n_finish={n_finish or 0}"

    @app.callback(
        Output("statistic-state", "value"),
        Output("statistic-state-output", "code"),
        Input("statistic-state-increase", "n_clicks"),
    )
    def update_statistic_value(n_clicks):
        value = 112893 + (n_clicks or 0) * 1000
        return value, f"value={value}"
