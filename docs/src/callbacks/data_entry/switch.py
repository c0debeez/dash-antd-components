"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

import dash_antd_components as dac


def disabled():
    return dac.Space(
        [
            dac.Switch(id="switch-disabled-control", disabled=True, defaultChecked=True),
            dac.Button("切换禁用状态", id="switch-disabled-toggle", type="primary"),
        ],
        vertical=True,
    )


def register_callbacks(app):
    @app.callback(
        Output("switch-disabled-control", "disabled"),
        Input("switch-disabled-toggle", "n_clicks"),
        State("switch-disabled-control", "disabled"),
        prevent_initial_call=True,
    )
    def toggle_switch_disabled(_, disabled):
        return not disabled

    @app.callback(
        Output("switch-state-output", "code"),
        Input("switch-state", "checked"),
    )
    def show_switch_state(checked):
        return f"checked={checked!r}"
