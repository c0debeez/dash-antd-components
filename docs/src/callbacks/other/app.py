"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, ctx, no_update

import dash_antd_components as dac


def register_callbacks(app):
    @app.callback(
        Output("app-basic-message-output", "children"),
        Output("app-basic-notification-output", "operation"),
        Output("app-basic-modal-output", "open"),
        Input("app-basic-message", "n_clicks"),
        Input("app-basic-notification", "n_clicks"),
        Input("app-basic-modal", "n_clicks"),
        Input("app-basic-modal-output", "n_confirm"),
        Input("app-basic-modal-output", "n_cancel"),
        prevent_initial_call=True,
    )
    def show_app_feedback(message_clicks, _, __, ___, ____):
        trigger = ctx.triggered_id
        if trigger == "app-basic-message":
            return dac.Message("Hello, Ant Design!", key=message_clicks, type="success"), no_update, no_update
        if trigger == "app-basic-notification":
            return no_update, "open", no_update
        if trigger == "app-basic-modal":
            return no_update, no_update, True
        return no_update, no_update, False

    @app.callback(
        Output("app-config-message-output", "children"),
        Output("app-config-notification-output", "operation"),
        Input("app-config-message", "n_clicks"),
        Input("app-config-notification", "n_clicks"),
        prevent_initial_call=True,
    )
    def show_configured_feedback(message_clicks, _):
        if ctx.triggered_id == "app-config-message":
            return dac.Message("App.message.maxCount = 1", key=message_clicks, type="success"), no_update
        return no_update, "open"

    @app.callback(
        Output("app-dash-provider", "message"),
        Output("app-dash-provider", "notification"),
        Output("app-dash-state", "code"),
        Input("app-dash-max-count", "value"),
        Input("app-dash-placement", "value"),
    )
    def configure_app(max_count, placement):
        message = {"maxCount": max_count}
        notification = {"placement": placement}
        state = f"message.maxCount={max_count}\nnotification.placement={placement}"
        return message, notification, state
