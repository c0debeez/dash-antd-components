"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import ALL, Input, Output, State, ctx, no_update

from ...utils.i18n import normalize_locale


def register_open_callbacks(app):
    @app.callback(
        Output({"type": "notification-basic", "kind": ALL}, "operation"),
        Input({"type": "notification-basic-button", "kind": ALL}, "n_clicks"),
        prevent_initial_call=True,
    )
    def open_basic_notification(_):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, dict):
            return [no_update] * 4
        triggered_kind = triggered_id["kind"]
        kinds = ["success", "info", "warning", "error"]
        return ["open" if kind == triggered_kind else no_update for kind in kinds]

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
                "The same notificationKey updates an existing notification instead of creating another."
                if english
                else "相同 notificationKey 会更新现有通知，而不是创建新通知。"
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
            "operation": Input("notification-state-notice", "operation"),
            "clicks": Input("notification-state-notice", "n_clicks"),
            "n_close": Input("notification-state-notice", "n_close"),
        },
    )
    def show_notification_state(operation, clicks, n_close):
        return f"operation={operation!r}\nn_clicks={clicks or 0}\nn_close={n_close or 0}"


def register_callbacks(app):
    register_open_callbacks(app)
    register_content_callbacks(app)
    register_state_callbacks(app)
