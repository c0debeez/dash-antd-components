"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output

import dash_antd_components as dac


def disabled():
    return dac.Tooltip(
        dac.Button("启用", id="tooltip-disabled-button"),
        id="tooltip-disabled",
        title=None,
    )


def register_callbacks(app):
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
    )
    def toggle_tooltip(n_clicks):
        disabled = not bool((n_clicks or 0) % 2)
        return (None, "启用") if disabled else ("提示文字", "禁用")

    @app.callback(
        Output("tooltip-state", "open"),
        Output("tooltip-state-output", "code"),
        Input("tooltip-state-switch", "checked"),
    )
    def update_tooltip_state(opened):
        return opened, f"open={opened!r}"
