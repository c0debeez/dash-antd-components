"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

import dash_antd_components as dac

from ...layouts.data_display.tooltip.layout import FORCE_ALIGN_JS
from ...utils.i18n import localize_component


def disabled():
    return dac.Tooltip(
        dac.Button("启用", id="tooltip-disabled-button"),
        id="tooltip-disabled",
        title=None,
    )


def register_callbacks(app):
    app.clientside_callback(
        FORCE_ALIGN_JS,
        Output("tooltip-align-content", "style"),
        Output("tooltip-align-popup", "forceAlign"),
        Input("tooltip-align-load", "n_clicks"),
        prevent_initial_call=True,
    )

    @app.callback(Output("tooltip-arrow", "arrow"), Input("tooltip-arrow-control", "value"))
    def update_tooltip_arrow(value):
        if value == "hide":
            return False
        if value == "center":
            return {"pointAtCenter": True}
        return True

    @app.callback(
        Output("tooltip-disabled", "title"),
        Output("tooltip-disabled-button", "children"),
        Input("tooltip-disabled-button", "n_clicks"),
        State("locale", "data"),
    )
    def toggle_tooltip(n_clicks, locale):
        disabled = not bool((n_clicks or 0) % 2)
        return (
            (None, localize_component("启用", locale))
            if disabled
            else (localize_component("提示文字", locale), localize_component("禁用", locale))
        )

    @app.callback(
        Output("tooltip-state", "open"),
        Output("tooltip-state-output", "code"),
        Input("tooltip-state-switch", "checked"),
    )
    def update_tooltip_state(opened):
        return opened, f"open={opened!r}"
