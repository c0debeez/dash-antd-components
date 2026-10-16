"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

from ...utils.i18n import localize_component


def register_callbacks(app):
    @app.callback(Output("segmented-round", "size"), Input("segmented-shape-size", "value"))
    def update_segmented_size(size):
        return size

    @app.callback(
        Output("segmented-dynamic", "options"),
        Output("segmented-load-more", "disabled"),
        Input("segmented-load-more", "n_clicks"),
        State("locale", "data"),
    )
    def load_segmented_options(n_clicks, locale):
        options = ["每日", "每周", "每月"]
        if n_clicks:
            return localize_component([*options, "每季度", "每年"], locale), True
        return localize_component(options, locale), False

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
