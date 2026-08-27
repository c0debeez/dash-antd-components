import time

from dash import Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    deadline = int(time.time() * 1000) + 2 * 24 * 60 * 60 * 1000 + 30 * 1000
    return dac.Space(
        [
            dac.CountDown(date=deadline),
            dac.CountDown(date=deadline, format="D 天 HH 时 mm 分 ss 秒"),
        ],
        size="large",
        wrap=True,
    )


def controls():
    deadline = int(time.time() * 1000) + 60 * 1000
    return dac.Flex(
        [
            dac.CountDown(id="countdown-control", date=deadline),
            dac.Space(
                [
                    dac.Button("开始", id="countdown-start", type="primary"),
                    dac.Button("暂停", id="countdown-pause"),
                    dac.Button("停止", id="countdown-stop"),
                ],
                wrap=True,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(id="countdown-output", language="json", theme="system"),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def ten_second_countdown():
    return dac.Space(
        [
            dac.Button("倒计时 10 秒", id="countdown-ten-second-trigger", type="primary"),
            dac.Text(id="countdown-ten-second-output"),
            dac.CountDown(
                id="countdown-ten-second",
                date=int(time.time() * 1000) + 10_000,
                autoStart=False,
                emitTicks=True,
                style={"display": "none"},
            ),
        ],
        vertical=True,
        align="start",
    )


def notice_countdown():
    return dac.Space(
        [
            dac.Button("刷新示例", id="countdown-notice-refresh", type="primary"),
            html.Div(id="countdown-notice-container"),
        ],
        vertical=True,
        align="start",
    )


TEN_SECOND_CALLBACK = """@app.callback(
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
)
def update_ten_second_countdown(status, seconds):
    if status != "started" or seconds == 0:
        return None

    return f"还剩 {seconds} 秒"
"""


NOTICE_CALLBACK = """@app.callback(
    Output("countdown-notice-container", "children"),
    Input("countdown-notice-refresh", "n_clicks"),
    prevent_initial_call=True,
)
def refresh_notice_countdown(_):
    return html.Div(
        [
            html.Div(
                (
                    "用户须知：请在继续操作前完整阅读本说明。"
                    "本段内容用于演示阅读倒计时，实际项目中请替换为正式的服务条款、隐私说明和数据处理规则。"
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
                "我已知晓用户须知内容（10s）",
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
)
def update_notice_countdown(status, seconds):
    if status == "completed" or seconds == 0:
        return "我已知晓用户须知内容", False

    return f"我已知晓用户须知内容（{seconds or 10}s）", True
"""


CONTROL_CALLBACK = """@app.callback(
    Output("countdown-control", "operation"),
    Input("countdown-start", "n_clicks"),
    Input("countdown-pause", "n_clicks"),
    Input("countdown-stop", "n_clicks"),
    prevent_initial_call=True,
)
def control_countdown(_, __, ___):
    return {
        "countdown-start": "start",
        "countdown-pause": "pause",
        "countdown-stop": "stop",
    }[ctx.triggered_id]


@app.callback(
    Output("countdown-output", "code"),
    Input("countdown-control", "status"),
    Input("countdown-control", "total"),
    Input("countdown-control", "n_complete"),
)
def show_countdown_state(status, total, completes):
    return (
        f"status={status or 'idle'}\n"
        f"total={total}\n"
        f"n_complete={completes or 0}"
    )
"""


DEMOS = (
    DemoSpec("countdown-basic", "countdown", "基本", "展示默认格式和包含天数的自定义格式。", basic),
    DemoSpec(
        "countdown-ten-second",
        "countdown",
        "10 秒倒计时",
        "通过 Dash 回调启动倒计时，并监听 seconds 显示当前剩余秒数。",
        ten_second_countdown,
        python_callback=TEN_SECOND_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "countdown-notice",
        "countdown",
        "经典使用场景",
        "倒计时结束后解锁用户须知确认按钮。",
        notice_countdown,
        python_callback=NOTICE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "countdown-controls",
        "countdown",
        "Dash 控制与状态",
        "开始、暂停或停止计时器；默认仅同步生命周期状态，不同步每秒 tick。",
        controls,
        python_callback=CONTROL_CALLBACK,
        source="dash",
    ),
)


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
    )
    def update_ten_second_countdown(status, seconds):
        if status != "started" or seconds == 0:
            return None

        return f"还剩 {seconds} 秒"

    @app.callback(
        Output("countdown-notice-container", "children"),
        Input("countdown-notice-refresh", "n_clicks"),
        prevent_initial_call=True,
    )
    def refresh_notice_countdown(_):
        return html.Div(
            [
                html.Div(
                    (
                        "用户须知：请在继续操作前完整阅读本说明。"
                        "本段内容用于演示阅读倒计时，实际项目中请替换为正式的服务条款、隐私说明和数据处理规则。"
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
                    "我已知晓用户须知内容（10s）",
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
    )
    def update_notice_countdown(status, seconds):
        if status == "completed" or seconds == 0:
            return "我已知晓用户须知内容", False

        return f"我已知晓用户须知内容（{seconds or 10}s）", True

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
