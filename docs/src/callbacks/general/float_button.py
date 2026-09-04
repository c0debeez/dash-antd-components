"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output

import dash_antd_components as dac

DEBOUNCE_CALLBACK_JS = "function (nClicks) { return `n_clicks: ${nClicks || 0}`; }"


def register_callbacks(app):
    @app.callback(
        Output("float-button-basic-output", "children"),
        Input("float-button-basic-trigger", "n_clicks"),
        prevent_initial_call=True,
    )
    def show_basic_clicks(n_clicks):
        return dac.Message(f"n_clicks: {n_clicks or 0}", type="success")

    @app.callback(
        Output("float-button-menu-output", "children"),
        Output("float-button-menu-hover-output", "children"),
        Input("float-button-menu-click", "open"),
        Input("float-button-menu-hover", "open"),
    )
    def show_menu_open(click_open, hover_open):
        return (
            f"click open: {bool(click_open)}",
            f"hover open: {bool(hover_open)}",
        )

    @app.callback(
        Output("float-button-controlled-circle", "open"),
        Output("float-button-controlled-square", "open"),
        Input("float-button-controlled-switch", "checked"),
    )
    def control_groups(is_open):
        return is_open, is_open

    app.clientside_callback(
        DEBOUNCE_CALLBACK_JS,
        Output("float-button-debounce-output", "children"),
        Input("float-button-debounce-trigger", "n_clicks"),
    )
