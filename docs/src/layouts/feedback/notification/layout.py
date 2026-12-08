from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec


def notification(
    notification_id,
    *,
    title="通知标题",
    description="这是通知提醒框的内容。",
    **kwargs,
):
    return dac.Notification(
        id=notification_id,
        title=title,
        description=description,
        closable=True,
        operation=None,
        **kwargs,
    )


def basic():
    kinds = [
        ("success", "成功"),
        ("info", "信息"),
        ("warning", "警告"),
        ("error", "错误"),
    ]
    return html.Div(
        [
            dac.Space(
                [
                    dac.Button(
                        label,
                        id={"type": "notification-basic-button", "kind": kind},
                    )
                    for kind, label in kinds
                ],
                wrap=True,
            ),
            dac.Fragment(id="notification-basic-output"),
        ]
    )


def duration():
    return html.Div(
        [
            dac.Space(
                [
                    dac.Button("默认 4.5 秒", id="notification-duration-default"),
                    dac.Button("不自动关闭", id="notification-duration-persistent"),
                ],
                wrap=True,
            ),
            notification("notification-duration-default-notice"),
            notification(
                "notification-duration-persistent-notice",
                title="需要手动关闭",
                duration=0,
            ),
        ]
    )


def custom_icon():
    return html.Div(
        [
            dac.Button("自定义图标", id="notification-custom-icon"),
            notification(
                "notification-custom-icon-notice",
                icon=dac.Icon(icon="smile-outlined", style={"color": "var(--ant-color-success)"}),
            ),
        ]
    )


def custom_actions():
    return html.Div(
        [
            dac.Button("自定义操作", id="notification-custom-actions"),
            html.Span(id="notification-action-result", role="status", style={"marginInlineStart": 12}),
            notification(
                "notification-custom-actions-notice",
                notificationKey="notification-demo-actions",
                title="文件已经准备好",
                description="可以立即下载，也可以稍后在文件中心查看。",
                actions=dac.Space(
                    [
                        dac.Button("稍后处理", id="notification-action-later", size="small"),
                        dac.Button("立即查看", id="notification-action-view", size="small", type="primary"),
                    ]
                ),
                duration=0,
            ),
        ]
    )


def placement():
    return dac.Flex(
        [
            dac.Select(
                id="notification-placement-select",
                value="topRight",
                options=[
                    {"label": placement, "value": placement}
                    for placement in (
                        "top",
                        "topLeft",
                        "topRight",
                        "bottom",
                        "bottomLeft",
                        "bottomRight",
                    )
                ],
                style={"width": 180},
            ),
            dac.Button("打开通知", id="notification-placement-open", type="primary"),
            notification("notification-placement-notice", placement="topRight"),
        ],
        gap="small",
        wrap=True,
        align="center",
    )


def update_notice():
    return html.Div(
        [
            dac.Button("更新通知内容", id="notification-update-open", type="primary"),
            notification(
                "notification-update-notice",
                notificationKey="notification-update-key",
                duration=0,
            ),
        ]
    )


def stack():
    return dac.Flex(
        [
            dac.Space(
                [
                    "启用：",
                    dac.Switch(id="notification-stack-enabled", checked=True),
                    "阈值：",
                    dac.InputNumber(id="notification-stack-threshold", value=3, min=1, max=10, precision=0),
                ],
                wrap=True,
            ),
            dac.Button("连续打开通知", id="notification-stack-open", type="primary"),
            notification(
                "notification-stack-notice",
                stack={"threshold": 3},
                duration=0,
            ),
        ],
        vertical=True,
        align="start",
        gap="small",
    )


def progress():
    return html.Div(
        [
            dac.Space(
                [
                    dac.Button("悬停时暂停", id="notification-progress-pause"),
                    dac.Button("悬停时不暂停", id="notification-progress-continue"),
                ],
                wrap=True,
            ),
            notification(
                "notification-progress-pause-notice",
                showProgress=True,
                pauseOnHover=True,
            ),
            notification(
                "notification-progress-continue-notice",
                showProgress=True,
                pauseOnHover=False,
            ),
        ]
    )


def progress_color():
    return dac.ConfigProvider(
        html.Div(
            [
                dac.Button("自定义进度条颜色", id="notification-progress-custom"),
                notification(
                    "notification-progress-custom-notice",
                    showProgress=True,
                    pauseOnHover=True,
                    stack=False,
                ),
            ]
        ),
        theme={"components": {"Notification": {"progressBg": "linear-gradient(90deg, #52c41a, #1677ff)"}}},
    )


def context_notice():
    return dac.ConfigProvider(
        dac.App(
            dac.Space(
                [
                    dac.Input(id="notification-context-value", value="Ant Design"),
                    dac.Button("打开通知", id="notification-context-open", type="primary"),
                    notification("notification-context-notice"),
                ],
                wrap=True,
            ),
            notification={"placement": "bottomLeft"},
        ),
        theme={"components": {"Notification": {"colorInfoBg": "#e6f4ff"}}},
    )


def standalone():
    return html.Div(
        [
            dac.Button("独立显示通知", id="notification-standalone-open"),
            notification("notification-standalone-notice", stack=False),
        ]
    )


def semantic_style():
    return html.Div(
        [
            dac.Space(
                [
                    dac.Button("对象样式", id="notification-style-object"),
                    dac.Button("Python 样式", id="notification-style-function"),
                ],
                wrap=True,
            ),
            notification(
                "notification-style-object-notice",
                classNames={"root": "notification-semantic-root"},
                styles={
                    "root": {
                        "border": "2px dashed var(--ant-color-primary)",
                    },
                    "title": {"color": "var(--ant-color-primary)"},
                },
            ),
            notification(
                "notification-style-function-notice",
                type="success",
                classNames={"root": "notification-semantic-function-root", "title": "notification-semantic-function-title"},
                styles={
                    "root": {"border": "2px dashed var(--ant-color-success)"},
                    "title": {"color": "var(--ant-color-success)"},
                },
            ),
        ]
    )


def destroy():
    return html.Div(
        [
            dac.Space(
                [
                    dac.Button("打开持久通知", id="notification-destroy-open"),
                    dac.Button("销毁通知", id="notification-destroy-close", danger=True),
                ],
                wrap=True,
            ),
            notification(
                "notification-destroy-notice",
                notificationKey="notification-destroy-key",
                duration=0,
            ),
        ]
    )


def dash_state():
    return dac.Flex(
        [
            dac.Button("打开可交互通知", id="notification-state-open", type="primary"),
            notification(
                "notification-state-notice",
                title="点击或关闭此通知",
                duration=0,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "n_clicks=0\nn_close=0",
                            id="notification-state-output",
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
        gap="medium",
        align="start",
    )


TRIGGER_CALLBACK = """@app.callback(
    Output("notification-basic-output", "children"),
    Input({"type": "notification-basic-button", "kind": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def open_basic_notification(_):
    triggered_kind = ctx.triggered_id["kind"]
    labels = {"success": "成功通知", "info": "信息通知", "warning": "警告通知", "error": "错误通知"}
    return dac.Notification(
        title=labels[triggered_kind],
        description="这是通知提醒框的内容。",
        type=triggered_kind,
        notificationKey=triggered_kind,
        operation="open",
    )
"""

DURATION_CALLBACK = """@app.callback(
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
"""

ACTIONS_CALLBACK = """@app.callback(
    Output("notification-custom-actions-notice", "operation"),
    Output("notification-action-result", "children"),
    Input("notification-custom-actions", "n_clicks"),
    Input("notification-action-later", "n_clicks"),
    Input("notification-action-view", "n_clicks"),
    prevent_initial_call=True,
)
def control_notification_actions(_, later, view):
    if ctx.triggered_id == "notification-custom-actions":
        return "open", ""
    if ctx.triggered_id == "notification-action-later" and later:
        return "destroy", "已安排稍后处理。"
    if ctx.triggered_id == "notification-action-view" and view:
        return "destroy", "文件预览：示例报告"
    return no_update, no_update
"""


def open_callback(button_id, notice_id):
    return f"""app.clientside_callback(
    'clicks => clicks ? "open" : dash_clientside.no_update',
    Output("{notice_id}", "operation"),
    Input("{button_id}", "n_clicks"),
    prevent_initial_call=True,
)
"""


CONTEXT_CALLBACK = """@app.callback(
    Output("notification-context-notice", "description"),
    Output("notification-context-notice", "operation"),
    Input("notification-context-open", "n_clicks"),
    State("notification-context-value", "value"),
    prevent_initial_call=True,
)
def open_context_notification(_, value):
    return value, "open"
"""

PLACEMENT_CALLBACK = """@app.callback(
    Output("notification-placement-notice", "placement"),
    Output("notification-placement-notice", "operation"),
    Input("notification-placement-open", "n_clicks"),
    State("notification-placement-select", "value"),
    prevent_initial_call=True,
)
def open_placed_notification(n_clicks, placement):
    return placement, "open"
"""

UPDATE_CALLBACK = """@app.callback(
    Output("notification-update-notice", "title"),
    Output("notification-update-notice", "description"),
    Output("notification-update-notice", "operation"),
    Input("notification-update-open", "n_clicks"),
    prevent_initial_call=True,
)
def update_notification(n_clicks):
    return (
        f"通知已更新 {n_clicks} 次",
        "相同 key 会更新现有通知，而不是创建新通知。",
        "open",
    )
"""

STACK_CALLBACK = """@app.callback(
    Output("notification-stack-notice", "stack"),
    Output("notification-stack-threshold", "disabled"),
    Input("notification-stack-enabled", "checked"),
    Input("notification-stack-threshold", "value"),
)
def configure_stack(enabled, threshold):
    return ({"threshold": int(threshold or 1)} if enabled else False), not enabled


@app.callback(
    Output("notification-stack-notice", "notificationKey"),
    Output("notification-stack-notice", "title"),
    Output("notification-stack-notice", "operation"),
    Input("notification-stack-open", "n_clicks"),
    prevent_initial_call=True,
)
def open_stacked_notification(n_clicks):
    return f"stack-{n_clicks}", f"通知 {n_clicks}", "open"
"""

PROGRESS_CALLBACK = """@app.callback(
    Output("notification-progress-pause-notice", "operation"),
    Output("notification-progress-continue-notice", "operation"),
    Input("notification-progress-pause", "n_clicks"),
    Input("notification-progress-continue", "n_clicks"),
    prevent_initial_call=True,
)
def open_progress_notification(pause_clicks, continue_clicks):
    if ctx.triggered_id == "notification-progress-pause":
        return "open", no_update
    return no_update, "open"
"""

STYLE_CALLBACK = """@app.callback(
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
"""

DESTROY_CALLBACK = """@app.callback(
    Output("notification-destroy-notice", "operation"),
    Input("notification-destroy-open", "n_clicks"),
    Input("notification-destroy-close", "n_clicks"),
    prevent_initial_call=True,
)
def control_notification(open_clicks, _):
    if ctx.triggered_id == "notification-destroy-close":
        return "destroy"
    return "open"
"""

STATE_CALLBACK = """@app.callback(
    Output("notification-state-notice", "operation"),
    Input("notification-state-open", "n_clicks"),
    prevent_initial_call=True,
)
def open_state_notification(n_clicks):
    return "open"


@app.callback(
    Output("notification-state-output", "code"),
    Input("notification-state-notice", "n_clicks"),
    Input("notification-state-notice", "n_close"),
)
def show_notification_state(clicks, n_close):
    return f"n_clicks={clicks or 0}\\nn_close={n_close or 0}"
"""

DEMOS = (
    DemoSpec(
        "notification-context",
        "notification",
        "应用上下文",
        "通知读取同一卡片内的输入值，并使用局部 App 的位置配置和主题。",
        context_notice,
        python_callback=CONTEXT_CALLBACK,
    ),
    DemoSpec(
        "notification-basic",
        "notification",
        "带有图标的通知提醒框",
        "提供成功、信息、警告和错误四种通知类型",
        basic,
        python_callback=TRIGGER_CALLBACK,
    ),
    DemoSpec(
        "notification-duration",
        "notification",
        "自动关闭的延时",
        "设置 duration 控制自动关闭时间，0 表示不自动关闭",
        duration,
        python_callback=DURATION_CALLBACK,
    ),
    DemoSpec(
        "notification-icon-actions",
        "notification",
        "自定义按钮",
        "操作按钮关闭指定通知，并回显所选操作。",
        custom_actions,
        python_callback=ACTIONS_CALLBACK,
    ),
    DemoSpec(
        "notification-custom-icon",
        "notification",
        "自定义图标",
        "使用 Dash 图标替换通知的默认图标。",
        custom_icon,
        python_callback=open_callback("notification-custom-icon", "notification-custom-icon-notice"),
    ),
    DemoSpec(
        "notification-standalone",
        "notification",
        "独立通知",
        "用独立通知实例演示静态方法的效果，不调用 React 静态方法。",
        standalone,
        python_callback=open_callback("notification-standalone-open", "notification-standalone-notice"),
    ),
    DemoSpec(
        "notification-progress-color",
        "notification",
        "自定义进度条颜色",
        "通过局部主题的 progressBg Token 设置进度条渐变。",
        progress_color,
        python_callback=open_callback("notification-progress-custom", "notification-progress-custom-notice"),
    ),
    DemoSpec(
        "notification-placement",
        "notification",
        "位置",
        "支持页面四角和上下居中的六种弹出位置",
        placement,
        python_callback=PLACEMENT_CALLBACK,
    ),
    DemoSpec(
        "notification-update",
        "notification",
        "更新消息内容",
        "使用相同 key 更新已经存在的通知",
        update_notice,
        python_callback=UPDATE_CALLBACK,
    ),
    DemoSpec(
        "notification-stack",
        "notification",
        "堆叠",
        "超过 stack 阈值时收起较早的通知",
        stack,
        python_callback=STACK_CALLBACK,
    ),
    DemoSpec(
        "notification-progress",
        "notification",
        "显示进度条",
        "显示剩余时间，并控制悬停时是否暂停",
        progress,
        python_callback=PROGRESS_CALLBACK,
    ),
    DemoSpec(
        "notification-semantic-style",
        "notification",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
        python_callback=STYLE_CALLBACK,
    ),
    DemoSpec(
        "notification-destroy",
        "notification",
        "销毁通知",
        "通过 operation 和 key 主动销毁持久通知",
        destroy,
        python_callback=DESTROY_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "notification-dash-state",
        "notification",
        "Dash 状态回调",
        "分别监听通知点击次数和关闭事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
