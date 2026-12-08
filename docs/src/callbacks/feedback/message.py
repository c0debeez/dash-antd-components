"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import uuid

from dash import ALL, Input, Output, State, ctx, no_update
from dash.exceptions import PreventUpdate

import dash_antd_components as dac

from ...layouts.feedback.message.layout import message_styles
from ...utils.i18n import localize_component, normalize_locale

LOADING_MESSAGE_KEY = str(uuid.uuid4())

UPDATE_MESSAGE_KEY = str(uuid.uuid4())


def register_callbacks(app):  # noqa: C901
    @app.callback(
        Output("message-basic", "children"),
        Input("message-basic-open", "n_clicks"),
        prevent_initial_call=True,
    )
    def show_basic_message(n_clicks):
        return dac.Message("Hello, Ant Design!", type="info", key=str(uuid.uuid4()))

    @app.callback(
        Output("message-duration", "children"),
        Input("message-duration-long", "n_clicks"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def show_duration_message(n_clicks, locale):
        return dac.Message(
            localize_component("这是一条成功提示，将在 10 秒后关闭", locale),
            type="success",
            duration=10,
            key=str(uuid.uuid4()),
        )

    @app.callback(
        Output("message-loading", "children"),
        Output("message-loading-timer", "disabled"),
        Output("message-loading-timer", "n_intervals"),
        Input("message-loading-open", "n_clicks"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def show_loading_message(n_clicks, locale):
        return (
            dac.Message(
                localize_component("正在执行操作...", locale),
                type="loading",
                duration=0,
                key=LOADING_MESSAGE_KEY,
            ),
            False,
            0,
        )

    @app.callback(
        Output("message-loading", "children", allow_duplicate=True),
        Output("message-loading-timer", "disabled", allow_duplicate=True),
        Input("message-loading-timer", "n_intervals"),
        State("message-loading-open", "n_clicks"),
        prevent_initial_call=True,
    )
    def close_loading_message(n_intervals, n_clicks):
        if not n_intervals:
            return no_update, no_update
        return (
            dac.Message(
                operation="destroy",
                key=LOADING_MESSAGE_KEY,
            ),
            True,
        )

    @app.callback(
        Output("message-type", "children"),
        Input({"type": "message-type-button", "index": ALL}, "n_clicks"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def show_typed_message(clicks, locale):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, dict):
            return no_update
        message_type = triggered_id["index"]
        labels = {"success": "操作成功", "error": "操作失败", "warning": "请注意"}
        return dac.Message(localize_component(labels[message_type], locale), type=message_type, key=str(uuid.uuid4()))

    @app.callback(
        Output("message-config-notice", "content"),
        Output("message-config-notice", "operation"),
        Input("message-config-open", "n_clicks"),
        Input("message-config-destroy", "n_clicks"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def configure_message(open_clicks, destroy_clicks, locale):
        if ctx.triggered_id == "message-config-destroy":
            return no_update, "destroy"
        content = f"Configured message #{open_clicks}" if normalize_locale(locale) == "en-us" else f"第 {open_clicks} 条配置提示"
        return content, None

    @app.callback(
        Output("message-stack-app", "message"),
        Input("message-stack-enabled", "checked"),
        Input("message-stack-threshold", "value"),
    )
    def configure_message_stack(enabled, threshold):
        return {"stack": {"threshold": int(threshold or 1)} if enabled else False}

    @app.callback(
        Output("message-stack", "children"),
        Output("message-stack-command", "children"),
        Input("message-stack-open", "n_clicks"),
        Input("message-stack-destroy", "n_clicks"),
        State("message-stack", "children"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def update_stacked_messages(count, destroy_clicks, children, locale):
        if ctx.triggered_id == "message-stack-destroy":
            return [], dac.Message(operation="destroy")
        notices = children if isinstance(children, list) else ([] if children is None else [children])
        return (
            [
                *notices,
                dac.Message(
                    (f"Stacked message #{count}" if count % 2 else f"Stacked message #{count} with longer content")
                    if normalize_locale(locale) == "en-us"
                    else (f"第 {count} 条堆叠提示" if count % 2 else f"第 {count} 条内容稍长的堆叠提示"),
                    type="info",
                    duration=0,
                    key=str(uuid.uuid4()),
                ),
            ],
            no_update,
        )

    @app.callback(
        Output("message-update", "children"),
        Output("message-update-timer", "disabled"),
        Output("message-update-timer", "n_intervals"),
        Input("message-update-open", "n_clicks"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def start_message_update(n_clicks, locale):
        return dac.Message(localize_component("正在处理...", locale), type="loading", key=UPDATE_MESSAGE_KEY), False, 0

    @app.callback(
        Output("message-update", "children", allow_duplicate=True),
        Output("message-update-timer", "disabled", allow_duplicate=True),
        Input("message-update-timer", "n_intervals"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def finish_message_update(n_intervals, locale):
        if not n_intervals:
            return no_update, no_update
        return (
            dac.Message(localize_component("提示内容已更新", locale), type="success", duration=2, key=UPDATE_MESSAGE_KEY),
            True,
        )

    @app.callback(
        Output("message-sequence-notice", "content"),
        Output("message-sequence-notice", "type"),
        Output("message-sequence-step", "data"),
        Output("message-sequence-open", "disabled"),
        Input("message-sequence-open", "n_clicks"),
        Input("message-sequence-notice", "n_close"),
        State("message-sequence-step", "data"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def advance_message_sequence(clicks, closes, step, locale):
        if ctx.triggered_id == "message-sequence-open":
            if not clicks or step:
                raise PreventUpdate
            step = 1
        elif closes and step:
            step = (step + 1) % 4
        else:
            raise PreventUpdate
        messages = (
            (None, "info"),
            ("正在执行操作...", "loading"),
            ("加载完成", "success"),
            ("操作已完成", "info"),
        )
        content, kind = messages[step]
        return localize_component(content, locale), kind, step, step != 0

    @app.callback(
        Output("message-standalone-output", "children"),
        Input("message-standalone-open", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_standalone(clicks):
        return dac.Message("Hello, Ant Design!", type="info", config={}, key=f"standalone-{clicks}")

    @app.callback(
        Output("message-semantic-object", "children"),
        Output("message-semantic-python", "children"),
        Input("message-style-object", "n_clicks"),
        Input("message-style-python", "n_clicks"),
        prevent_initial_call=True,
    )
    def show_styled_message(object_clicks, function_clicks):
        if ctx.triggered_id == "message-style-object":
            return (
                dac.Message(
                    "This is a message with object styles",
                    type="success",
                    styles={
                        "root": {
                            "backgroundColor": "#f6ffed",
                            "border": "2px solid #95de64",
                            "borderRadius": 16,
                            "boxShadow": "4px 4px 0 #d9f7be",
                        },
                        "icon": {"color": "#237804"},
                        "title": {"color": "#237804", "fontWeight": 600},
                    },
                    key=str(uuid.uuid4()),
                ),
                no_update,
            )
        return no_update, dac.Message(
            "This is a message with Python styles",
            type="error",
            styles=message_styles("error"),
            key=str(uuid.uuid4()),
        )
