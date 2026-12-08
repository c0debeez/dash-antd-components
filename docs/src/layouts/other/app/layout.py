from __future__ import annotations

from dash import Input, Output

import dash_antd_components as dac

from ...spec import DemoSpec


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
            dac.Fragment(id="app-basic-message-output"),
            dac.Notification(
                id="app-basic-notification-output",
                title="来自 App 的通知",
                description="反馈组件可以在 App 提供的上下文中工作。",
                placement="topLeft",
                operation=None,
            ),
            dac.ModalConfirm(
                content="App 为消息、通知和对话框提供统一的上下文环境。",
                id="app-basic-modal-output",
                title="App 上下文",
                type="warning",
                open=False,
                okText="知道了",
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
            dac.Fragment(id="app-config-message-output"),
            dac.Notification(
                id="app-config-notification-output",
                title="配置后的通知",
                description="placement 由 App 的 notification 配置统一提供。",
                operation=None,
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


def feedback_pair(prefix, notification_title):
    return [
        dac.Space(
            [
                dac.Button("打开消息", id=f"{prefix}-message"),
                dac.Button("打开通知", id=f"{prefix}-notification"),
            ],
            wrap=True,
        ),
        dac.Fragment(id=f"{prefix}-message-output"),
        dac.Notification(id=f"{prefix}-notification-output", title=notification_title, operation=None),
    ]


def register_feedback_pair(app, prefix):
    @app.callback(
        Output(f"{prefix}-message-output", "children"),
        Input(f"{prefix}-message", "n_clicks"),
        prevent_initial_call=True,
    )
    def show_message(clicks):
        return dac.Message(f"#{clicks}", type="success")

    @app.callback(
        Output(f"{prefix}-notification-output", "operation"),
        Input(f"{prefix}-notification", "n_clicks"),
        prevent_initial_call=True,
    )
    def show_notification(_):
        return "open"


def nested():
    return dac.App(
        dac.Flex(
            [
                dac.Card(
                    [
                        dac.Text("外层 App", strong=True),
                        dac.Paragraph("最多三条消息，通知显示在右上角。"),
                        *feedback_pair("app-nested-outer", "外层 App"),
                    ],
                    className="min-w-56",
                ),
                dac.App(
                    dac.Card(
                        [
                            dac.Text("内嵌 App", strong=True),
                            dac.Paragraph("最多一条消息，通知显示在左下角。"),
                            *feedback_pair("app-nested-inner", "内嵌 App"),
                        ],
                        className="min-w-56",
                    ),
                    message={"maxCount": 1},
                    notification={"placement": "bottomLeft"},
                ),
            ],
            wrap=True,
            gap="middle",
        ),
        message={"maxCount": 3},
        notification={"placement": "topRight"},
    )


def dash_config():
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Select(
                        id="app-dash-max-count",
                        value=3,
                        allowClear=False,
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
                        allowClear=False,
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
                    [
                        dac.Paragraph("调整控件后，Dash 回调会更新 App 的 message 和 notification 配置。"),
                        *feedback_pair("app-dash", "配置后的通知"),
                    ],
                    className="max-w-xl",
                ),
                id="app-dash-provider",
                message={"maxCount": 3},
                notification={"placement": "topRight"},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "message.maxCount=3\nnotification.placement=topRight",
                            id="app-dash-state",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="middle",
        align="start",
    )


BASIC_CALLBACK = """
@app.callback(
    Output("app-basic-message-output", "children"),
    Output("app-basic-notification-output", "operation"),
    Output("app-basic-modal-output", "open"),
    Input("app-basic-message", "n_clicks"),
    Input("app-basic-notification", "n_clicks"),
    Input("app-basic-modal", "n_clicks"),
    prevent_initial_call=True,
)
def show_app_feedback(message_clicks, _, __):
    trigger = ctx.triggered_id
    if trigger == "app-basic-message":
        return dac.Message("Hello, Ant Design!", key=message_clicks, type="success"), no_update, no_update
    if trigger == "app-basic-notification":
        return no_update, "open", no_update
    return no_update, no_update, True
"""

CONFIG_CALLBACK = """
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


register_feedback_pair(app, "app-dash")
"""


DEMOS = (
    DemoSpec(
        "app-basic",
        "app",
        "基本用法",
        "App 为 Message、Notification 和 Modal 提供统一的上下文环境",
        basic,
        python_callback=BASIC_CALLBACK,
    ),
    DemoSpec(
        "app-hooks-config",
        "app",
        "实例配置",
        "通过 message 和 notification 设置 App 内反馈实例的全局配置",
        hooks_config,
        python_callback=CONFIG_CALLBACK,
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
        python_callback='register_feedback_pair(app, "app-nested-outer")\nregister_feedback_pair(app, "app-nested-inner")',
        python_callback_dependencies=("register_feedback_pair",),
    ),
    DemoSpec(
        "app-dash-config",
        "app",
        "Dash 配置回调",
        "通过 Dash 回调动态更新 App 的消息数量限制和通知位置",
        dash_config,
        python_callback=DASH_CONFIG_CALLBACK,
        python_callback_dependencies=("register_feedback_pair",),
        source="dash",
    ),
)
