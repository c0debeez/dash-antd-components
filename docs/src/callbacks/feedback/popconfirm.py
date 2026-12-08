"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import time

from dash import Input, Output, State, ctx, no_update

from ...layouts.feedback.popconfirm.layout import PROMISE_JS
from ...utils.i18n import normalize_locale


def register_callbacks(app):
    app.clientside_callback(
        PROMISE_JS,
        Output("popconfirm-promise", "open"),
        Output("popconfirm-promise", "okButtonProps"),
        Output("popconfirm-promise-result", "hidden"),
        Input("popconfirm-promise", "n_confirm"),
        prevent_initial_call=True,
    )

    @app.callback(Output("popconfirm-condition", "disabled"), Input("popconfirm-condition-switch", "checked"))
    def set_direct_execution(direct):
        return direct

    @app.callback(
        Output("popconfirm-condition-output", "children"),
        Input("popconfirm-condition-button", "n_clicks"),
        Input("popconfirm-condition", "n_confirm"),
        State("popconfirm-condition-switch", "checked"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def show_conditional_result(_, confirms, direct, locale):
        english = normalize_locale(locale) == "en-us"
        if ctx.triggered_id == "popconfirm-condition-button" and direct:
            return "Executed directly" if english else "已直接执行"
        if ctx.triggered_id == "popconfirm-condition":
            return f"Confirmed {confirms} times" if english else f"已确认执行 {confirms} 次"
        return no_update

    @app.callback(
        Output("popconfirm-async", "open"),
        Output("popconfirm-async-output", "children"),
        Input("popconfirm-async", "n_confirm"),
        State("locale", "data"),
        prevent_initial_call=True,
        running=[(Output("popconfirm-async", "okButtonProps"), {"loading": True}, {"loading": False})],
    )
    def submit_popconfirm(_, locale):
        time.sleep(2)
        return False, "Confirmed" if normalize_locale(locale) == "en-us" else "已确认执行"

    @app.callback(
        Output("popconfirm-state-output", "code"),
        Input("popconfirm-state", "open"),
        Input("popconfirm-state", "n_confirm"),
        Input("popconfirm-state", "n_cancel"),
    )
    def show_popconfirm_state(opened, confirms, cancels):
        return f"open={opened!r}\nn_confirm={confirms or 0}\nn_cancel={cancels or 0}"
