"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import ALL, Input, Output, State, ctx, no_update

import dash_antd_components as dac

from ...utils.i18n import normalize_locale


def register_open_callbacks(app):
    @app.callback(
        Output("notification-basic-output", "children"),
        Input({"type": "notification-basic-button", "kind": ALL}, "n_clicks"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def open_basic_notification(_, locale):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, dict):
            return no_update
        triggered_kind = triggered_id["kind"]
        english = normalize_locale(locale) == "en-us"
        labels = (
            {"success": "Success", "info": "Info", "warning": "Warning", "error": "Error"}
            if english
            else {"success": "成功", "info": "信息", "warning": "警告", "error": "错误"}
        )
        return dac.Notification(
            title=f"{labels[triggered_kind]} notification" if english else f"{labels[triggered_kind]}通知",
            description="Notification content." if english else "这是通知提醒框的内容。",
            type=triggered_kind,
            key=triggered_kind,
        )

    @app.callback(
        Output("notification-duration-default-notice", "operation"),
        Output("notification-duration-persistent-notice", "operation"),
        Input("notification-duration-default", "n_clicks"),
        Input("notification-duration-persistent", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_duration_notification(default_clicks, persistent_clicks):
        if ctx.triggered_id == "notification-duration-default":
            return "open", no_update
        return no_update, "open"

    @app.callback(
        Output("notification-custom-icon-notice", "operation"),
        Output("notification-custom-actions-notice", "operation"),
        Input("notification-custom-icon", "n_clicks"),
        Input("notification-custom-actions", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_custom_notification(icon_clicks, action_clicks):
        if ctx.triggered_id == "notification-custom-icon":
            return "open", no_update
        return no_update, "open"

    @app.callback(
        Output("notification-placement-notice", "placement"),
        Output("notification-placement-notice", "operation"),
        Input("notification-placement-open", "n_clicks"),
        State("notification-placement-select", "value"),
        prevent_initial_call=True,
    )
    def open_placed_notification(n_clicks, selected_placement):
        return selected_placement, "open"


def register_content_callbacks(app):
    @app.callback(
        Output("notification-update-notice", "title"),
        Output("notification-update-notice", "description"),
        Output("notification-update-notice", "operation"),
        Input("notification-update-open", "n_clicks"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def update_notification(n_clicks, locale):
        english = normalize_locale(locale) == "en-us"
        return (
            f"Notification updated {n_clicks} times" if english else f"通知已更新 {n_clicks} 次",
            (
                "The same key updates an existing notification instead of creating another."
                if english
                else "相同 key 会更新现有通知，而不是创建新通知。"
            ),
            "open",
        )

    @app.callback(
        Output("notification-stack-notice", "notificationKey"),
        Output("notification-stack-notice", "title"),
        Output("notification-stack-notice", "operation"),
        Input("notification-stack-open", "n_clicks"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def open_stacked_notification(n_clicks, locale):
        title = f"Notification {n_clicks}" if normalize_locale(locale) == "en-us" else f"通知 {n_clicks}"
        return f"stack-{n_clicks}", title, "open"

    @app.callback(
        Output("notification-progress-pause-notice", "operation"),
        Output("notification-progress-continue-notice", "operation"),
        Output("notification-progress-custom-notice", "operation"),
        prevent_initial_call=True,
        inputs={
            "pause_clicks": Input("notification-progress-pause", "n_clicks"),
            "continue_clicks": Input("notification-progress-continue", "n_clicks"),
            "custom_clicks": Input("notification-progress-custom", "n_clicks"),
        },
    )
    def open_progress_notification(pause_clicks, continue_clicks, custom_clicks):
        if ctx.triggered_id == "notification-progress-pause":
            return "open", no_update, no_update
        if ctx.triggered_id == "notification-progress-continue":
            return no_update, "open", no_update
        return no_update, no_update, "open"

    @app.callback(
        Output("notification-style-object-notice", "operation"),
        Output("notification-style-function-notice", "operation"),
        Input("notification-style-object", "n_clicks"),
        Input("notification-style-function", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_styled_notification(object_clicks, function_clicks):
        if ctx.triggered_id == "notification-style-object":
            return "open", no_update
        return no_update, "open"


def register_state_callbacks(app):
    @app.callback(
        Output("notification-destroy-notice", "operation"),
        Input("notification-destroy-open", "n_clicks"),
        Input("notification-destroy-close", "n_clicks"),
        prevent_initial_call=True,
    )
    def control_notification(_, __):
        if ctx.triggered_id == "notification-destroy-close":
            return "destroy"
        return "open"

    @app.callback(
        Output("notification-state-notice", "operation"),
        Input("notification-state-open", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_state_notification(n_clicks):
        return "open"

    @app.callback(
        Output("notification-state-output", "code"),
        inputs={
            "clicks": Input("notification-state-notice", "n_clicks"),
            "n_close": Input("notification-state-notice", "n_close"),
        },
    )
    def show_notification_state(clicks, n_close):
        return f"n_clicks={clicks or 0}\nn_close={n_close or 0}"


def register_callbacks(app):
    register_open_callbacks(app)
    register_content_callbacks(app)
    register_state_callbacks(app)
