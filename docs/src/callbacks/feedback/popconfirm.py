"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import time

from dash import Input, Output, State, ctx, no_update

import dash_antd_components as dac


def register_callbacks(app):
    @app.callback(Output("popconfirm-condition", "disabled"), Input("popconfirm-condition-switch", "checked"))
    def set_direct_execution(direct):
        return direct

    @app.callback(
        Output("popconfirm-condition-output", "children"),
        Input("popconfirm-condition-button", "n_clicks"),
        Input("popconfirm-condition", "n_confirm"),
        State("popconfirm-condition-switch", "checked"),
        prevent_initial_call=True,
    )
    def show_conditional_result(_, confirms, direct):
        if ctx.triggered_id == "popconfirm-condition-button" and direct:
            return "已直接执行"
        if ctx.triggered_id == "popconfirm-condition":
            return f"已确认执行 {confirms} 次"
        return no_update

    @app.callback(
        Output("popconfirm-async", "open"),
        Output("popconfirm-async-output", "children"),
        Input("popconfirm-async", "n_confirm"),
        prevent_initial_call=True,
        running=[(Output("popconfirm-async", "okButtonProps"), {"loading": True}, {"loading": False})],
    )
    def submit_popconfirm(_):
        time.sleep(1)
        return False, dac.Message("已确认执行", type="success")

    @app.callback(
        Output("popconfirm-state-output", "code"),
        Input("popconfirm-state", "open"),
        Input("popconfirm-state", "n_confirm"),
        Input("popconfirm-state", "n_cancel"),
        Input("popconfirm-state", "n_popup_clicks"),
    )
    def show_popconfirm_state(opened, confirms, cancels, popup_clicks):
        return (
            f"open={opened!r}\nn_confirm={confirms or 0}\nn_cancel={cancels or 0}\nn_popup_clicks={popup_clicks or 0}"
        )
