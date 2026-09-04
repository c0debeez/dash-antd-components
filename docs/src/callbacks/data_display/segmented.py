"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(Output("segmented-round", "size"), Input("segmented-shape-size", "value"))
    def update_segmented_size(size):
        return size

    @app.callback(
        Output("segmented-dynamic", "options"),
        Output("segmented-load-more", "disabled"),
        Input("segmented-load-more", "n_clicks"),
    )
    def load_segmented_options(n_clicks):
        options = ["每日", "每周", "每月"]
        if n_clicks:
            return [*options, "每季度", "每年"], True
        return options, False

    @app.callback(
        Output("segmented-controlled-output", "code"),
        Input("segmented-controlled", "value"),
    )
    def show_controlled_segmented(value):
        return f"value={value!r}"

    @app.callback(
        Output("segmented-state-output", "code"),
        Input("segmented-state", "value"),
    )
    def show_segmented_state(value):
        return f"value={value!r}"
