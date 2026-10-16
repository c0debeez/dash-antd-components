"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import time

from dash import Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ...utils.i18n import localize_component, normalize_locale


def register_callbacks(app):  # noqa: C901
    @app.callback(
        Output("countdown-ten-second", "date"),
        Output("countdown-ten-second", "operation"),
        Input("countdown-ten-second-trigger", "n_clicks"),
        State("countdown-ten-second", "status"),
        prevent_initial_call=True,
    )
    def trigger_ten_second_countdown(_, status):
        if status == "started":
            return no_update, no_update

        return int(time.time() * 1000) + 10_000, "start"

    @app.callback(
        Output("countdown-ten-second-output", "children"),
        Input("countdown-ten-second", "status"),
        Input("countdown-ten-second", "seconds"),
        State("locale", "data"),
    )
    def update_ten_second_countdown(status, seconds, locale):
        if status != "started" or seconds == 0:
            return None

        return f"{seconds} seconds remaining" if normalize_locale(locale) == "en-us" else f"还剩 {seconds} 秒"

    @app.callback(
        Output("countdown-notice-container", "children"),
        Input("countdown-notice-refresh", "n_clicks"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def refresh_notice_countdown(_, locale):
        return html.Div(
            [
                html.Div(
                    localize_component(
                        (
                            "用户须知：请在继续操作前完整阅读本说明。"
                            "本段内容用于演示阅读倒计时，实际项目中请替换为正式的服务条款、隐私说明和数据处理规则。"
                        ),
                        locale,
                    )
                    * 8,
                    style={
                        "borderBottom": "1px solid #bfbfbf",
                        "paddingBottom": 15,
                        "maxHeight": 400,
                        "overflowY": "auto",
                    },
                ),
                dac.Button(
                    localize_component("我已知晓用户须知内容（10s）", locale),
                    id="countdown-notice-button",
                    type="primary",
                    block=True,
                    disabled=True,
                    style={"marginTop": 15},
                ),
                dac.CountDown(
                    id="countdown-notice-timer",
                    date=int(time.time() * 1000) + 10_000,
                    emitTicks=True,
                    style={"display": "none"},
                ),
            ],
            style={
                "border": "1px solid #bfbfbf",
                "padding": 20,
                "width": 300,
            },
        )

    @app.callback(
        Output("countdown-notice-button", "children"),
        Output("countdown-notice-button", "disabled"),
        Input("countdown-notice-timer", "status"),
        Input("countdown-notice-timer", "seconds"),
        State("locale", "data"),
    )
    def update_notice_countdown(status, seconds, locale):
        if status == "completed" or seconds == 0:
            return localize_component("我已知晓用户须知内容", locale), False

        label = (
            f"I have read the user notice ({seconds or 10}s)"
            if normalize_locale(locale) == "en-us"
            else f"我已知晓用户须知内容（{seconds or 10}s）"
        )
        return label, True

    @app.callback(
        Output("countdown-control", "operation"),
        prevent_initial_call=True,
        inputs={
            "_": Input("countdown-start", "n_clicks"),
            "__": Input("countdown-pause", "n_clicks"),
            "___": Input("countdown-stop", "n_clicks"),
        },
    )
    def control_countdown(_, __, ___):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, str):
            return no_update
        return {
            "countdown-start": "start",
            "countdown-pause": "pause",
            "countdown-stop": "stop",
        }[triggered_id]

    @app.callback(
        Output("countdown-output", "code"),
        inputs={
            "status": Input("countdown-control", "status"),
            "total": Input("countdown-control", "total"),
            "completes": Input("countdown-control", "n_complete"),
        },
    )
    def show_countdown_state(status, total, completes):
        return f"status={status or 'idle'}\ntotal={total}\nn_complete={completes or 0}"
