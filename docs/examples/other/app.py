from __future__ import annotations

from dash import Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return dac.App(
        [
            dac.Space(
                [
                    dac.Button("打开消息", id="app-basic-message", type="primary"),
                    dac.Button("打开通知", id="app-basic-notification"),
                    dac.Button("打开对话框", id="app-basic-modal"),
                ],
                wrap=True,
            ),
            dac.Message(id="app-basic-message-output"),
            dac.Notification(
                id="app-basic-notification-output",
                title="来自 App 的通知",
                description="反馈组件可以在 App 提供的上下文中工作。",
            ),
            dac.Modal(
                "App 为消息、通知和对话框提供统一的上下文环境。",
                id="app-basic-modal-output",
                title="App 上下文",
                open=False,
                okText="知道了",
                cancelText="取消",
            ),
        ]
    )


def hooks_config():
    return dac.App(
        [
            dac.Space(
                [
                    dac.Button("仅保留一条消息", id="app-config-message"),
                    dac.Button("在左下角显示通知", id="app-config-notification"),
                ],
                wrap=True,
            ),
            dac.Message(id="app-config-message-output"),
            dac.Notification(
                id="app-config-notification-output",
                title="配置后的通知",
                description="placement 由 App 的 notification 配置统一提供。",
            ),
        ],
        message={"maxCount": 1},
        notification={"placement": "bottomLeft"},
    )


def config_provider_order():
    return dac.ConfigProvider(
        dac.App(
            dac.Card(
                [
                    dac.Title("ConfigProvider 在外层", level=5),
                    dac.Paragraph("App 可以消费 ConfigProvider 提供的主题 Token。"),
                    dac.Button("主题按钮", type="primary"),
                ],
                className="max-w-md",
            )
        ),
        theme={
            "token": {
                "colorPrimary": "#13c2c2",
                "borderRadius": 10,
            }
        },
    )


def nested():
    return dac.App(
        dac.Flex(
            [
                dac.Card(
                    [
                        dac.Text("外层 App", strong=True),
                        dac.Paragraph("通常只需在应用顶层放置一个 App。"),
                    ],
                    className="min-w-56",
                ),
                dac.App(
                    dac.Card(
                        [
                            dac.Text("内嵌 App", strong=True),
                            dac.Paragraph("仅在需要隔离反馈配置时嵌套使用。"),
                        ],
                        className="min-w-56",
                    ),
                    message={"maxCount": 1},
                ),
            ],
            wrap=True,
            gap="middle",
        )
    )


def dash_config():
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Select(
                        id="app-dash-max-count",
                        value=3,
                        options=[
                            {"label": "最多 1 条消息", "value": 1},
                            {"label": "最多 3 条消息", "value": 3},
                            {"label": "最多 5 条消息", "value": 5},
                        ],
                        style={"width": 180},
                    ),
                    dac.Select(
                        id="app-dash-placement",
                        value="topRight",
                        options=[
                            {"label": "右上角", "value": "topRight"},
                            {"label": "左上角", "value": "topLeft"},
                            {"label": "右下角", "value": "bottomRight"},
                            {"label": "左下角", "value": "bottomLeft"},
                        ],
                        style={"width": 160},
                    ),
                ],
                wrap=True,
            ),
            dac.App(
                dac.Card(
                    "调整控件后，Dash 回调会更新 App 的 message 和 notification 配置。",
                    className="max-w-xl",
                ),
                id="app-dash-provider",
                message={"maxCount": 3},
                notification={"placement": "topRight"},
            ),
            dac.Prism(
                "message.maxCount=3\nnotification.placement=topRight",
                id="app-dash-state",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="middle",
        align="start",
    )


BASIC_CALLBACK = """
@app.callback(
    Output("app-basic-message-output", "content"),
    Output("app-basic-message-output", "n_messages"),
    Output("app-basic-notification-output", "n_notifications"),
    Output("app-basic-modal-output", "open"),
    Input("app-basic-message", "n_clicks"),
    Input("app-basic-notification", "n_clicks"),
    Input("app-basic-modal", "n_clicks"),
    Input("app-basic-modal-output", "n_confirms"),
    Input("app-basic-modal-output", "n_cancels"),
    State("app-basic-message-output", "n_messages"),
    State("app-basic-notification-output", "n_notifications"),
    prevent_initial_call=True,
)
def show_app_feedback(_, __, ___, ____, _____, messages, notifications):
    trigger = ctx.triggered_id
    if trigger == "app-basic-message":
        return "Hello, Ant Design!", (messages or 0) + 1, no_update, no_update
    if trigger == "app-basic-notification":
        return no_update, no_update, (notifications or 0) + 1, no_update
    if trigger == "app-basic-modal":
        return no_update, no_update, no_update, True
    return no_update, no_update, no_update, False
"""

CONFIG_CALLBACK = """
@app.callback(
    Output("app-config-message-output", "content"),
    Output("app-config-message-output", "n_messages"),
    Output("app-config-notification-output", "n_notifications"),
    Input("app-config-message", "n_clicks"),
    Input("app-config-notification", "n_clicks"),
    State("app-config-message-output", "n_messages"),
    State("app-config-notification-output", "n_notifications"),
    prevent_initial_call=True,
)
def show_configured_feedback(_, __, messages, notifications):
    if ctx.triggered_id == "app-config-message":
        return "App.message.maxCount = 1", (messages or 0) + 1, no_update
    return no_update, no_update, (notifications or 0) + 1
"""

DASH_CONFIG_CALLBACK = """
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
    state = (
        f"message.maxCount={max_count}\\n"
        f"notification.placement={placement}"
    )
    return message, notification, state
"""


DEMOS = (
    DemoSpec(
        "app-basic",
        "app",
        "基本用法",
        "App 为 Message、Notification 和 Modal 提供统一的上下文环境",
        basic,
        python_callback=BASIC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "app-hooks-config",
        "app",
        "实例配置",
        "通过 message 和 notification 设置 App 内反馈实例的全局配置",
        hooks_config,
        python_callback=CONFIG_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "app-config-provider-order",
        "app",
        "与 ConfigProvider 的先后顺序",
        "需要消费主题 Token 时，应将 App 放在 ConfigProvider 内部",
        config_provider_order,
    ),
    DemoSpec(
        "app-nested",
        "app",
        "内嵌使用场景",
        "通常不需要嵌套 App，仅在需要隔离反馈配置时使用",
        nested,
    ),
    DemoSpec(
        "app-dash-config",
        "app",
        "Dash 配置回调",
        "通过 Dash 回调动态更新 App 的消息数量限制和通知位置",
        dash_config,
        python_callback=DASH_CONFIG_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("app-basic-message-output", "content"),
        Output("app-basic-message-output", "n_messages"),
        Output("app-basic-notification-output", "n_notifications"),
        Output("app-basic-modal-output", "open"),
        Input("app-basic-message", "n_clicks"),
        Input("app-basic-notification", "n_clicks"),
        Input("app-basic-modal", "n_clicks"),
        Input("app-basic-modal-output", "n_confirms"),
        Input("app-basic-modal-output", "n_cancels"),
        State("app-basic-message-output", "n_messages"),
        State("app-basic-notification-output", "n_notifications"),
        prevent_initial_call=True,
    )
    def show_app_feedback(_, __, ___, ____, _____, messages, notifications):
        trigger = ctx.triggered_id
        if trigger == "app-basic-message":
            return "Hello, Ant Design!", (messages or 0) + 1, no_update, no_update
        if trigger == "app-basic-notification":
            return no_update, no_update, (notifications or 0) + 1, no_update
        if trigger == "app-basic-modal":
            return no_update, no_update, no_update, True
        return no_update, no_update, no_update, False

    @app.callback(
        Output("app-config-message-output", "content"),
        Output("app-config-message-output", "n_messages"),
        Output("app-config-notification-output", "n_notifications"),
        Input("app-config-message", "n_clicks"),
        Input("app-config-notification", "n_clicks"),
        State("app-config-message-output", "n_messages"),
        State("app-config-notification-output", "n_notifications"),
        prevent_initial_call=True,
    )
    def show_configured_feedback(_, __, messages, notifications):
        if ctx.triggered_id == "app-config-message":
            return "App.message.maxCount = 1", (messages or 0) + 1, no_update
        return no_update, no_update, (notifications or 0) + 1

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
