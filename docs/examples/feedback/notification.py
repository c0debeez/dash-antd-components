from __future__ import annotations

from dash import ALL, Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ..spec import DemoSpec


def _notification(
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
            *[
                _notification(
                    {"type": "notification-basic", "kind": kind},
                    type=kind,
                    title=f"{label}通知",
                )
                for kind, label in kinds
            ],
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
            _notification("notification-duration-default-notice"),
            _notification(
                "notification-duration-persistent-notice",
                title="需要手动关闭",
                duration=0,
            ),
        ]
    )


def icon_and_actions():
    return html.Div(
        [
            dac.Space(
                [
                    dac.Button("自定义图标", id="notification-custom-icon"),
                    dac.Button("自定义操作", id="notification-custom-actions"),
                ],
                wrap=True,
            ),
            _notification(
                "notification-custom-icon-notice",
                icon=dac.Icon(icon="SmileOutlined", style={"color": "var(--ant-color-success)"}),
            ),
            _notification(
                "notification-custom-actions-notice",
                title="文件已经准备好",
                description="可以立即下载，也可以稍后在文件中心查看。",
                actions=dac.Space(
                    [
                        dac.Button("稍后处理", size="small"),
                        dac.Button("立即查看", size="small", type="primary"),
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
            _notification("notification-placement-notice", placement="topRight"),
        ],
        gap="small",
        wrap=True,
        align="center",
    )


def update_notice():
    return html.Div(
        [
            dac.Button("更新通知内容", id="notification-update-open", type="primary"),
            _notification(
                "notification-update-notice",
                notificationKey="notification-update-key",
                duration=0,
            ),
        ]
    )


def stack():
    return html.Div(
        [
            dac.Button("连续打开通知", id="notification-stack-open", type="primary"),
            _notification(
                "notification-stack-notice",
                stack={"threshold": 3},
                duration=0,
            ),
        ]
    )


def progress():
    return html.Div(
        [
            dac.Space(
                [
                    dac.Button("悬停时暂停", id="notification-progress-pause"),
                    dac.Button("悬停时不暂停", id="notification-progress-continue"),
                    dac.Button("自定义进度条颜色", id="notification-progress-custom"),
                ],
                wrap=True,
            ),
            _notification(
                "notification-progress-pause-notice",
                showProgress=True,
                pauseOnHover=True,
            ),
            _notification(
                "notification-progress-continue-notice",
                showProgress=True,
                pauseOnHover=False,
            ),
            dac.ConfigProvider(
                _notification(
                    "notification-progress-custom-notice",
                    showProgress=True,
                    pauseOnHover=True,
                ),
                theme={"components": {"Notification": {"progressBg": "linear-gradient(90deg, #52c41a, #1677ff)"}}},
            ),
        ]
    )


def semantic_style():
    return html.Div(
        [
            dac.Space(
                [
                    dac.Button("对象样式", id="notification-style-object"),
                    dac.Button("函数样式", id="notification-style-function"),
                ],
                wrap=True,
            ),
            _notification(
                "notification-style-object-notice",
                classNames={"root": "notification-semantic-root"},
                styles={
                    "root": {
                        "border": "2px dashed var(--ant-color-primary)",
                    },
                    "title": {"color": "var(--ant-color-primary)"},
                },
            ),
            _notification(
                "notification-style-function-notice",
                type="success",
                classNames={"function": "notification.semanticClassNames"},
                styles={"function": "notification.semanticStyles"},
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
            _notification(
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
            _notification(
                "notification-state-notice",
                title="点击或关闭此通知",
                duration=0,
            ),
            dac.Prism(
                "n_notifications=0\nn_clicks=0\nn_closes=0",
                id="notification-state-output",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


NOTIFICATION_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.notification = dacfuncs.notification || {};

dacfuncs.notification.semanticClassNames = function () {
    return {
        root: "notification-semantic-function-root",
        title: "notification-semantic-function-title"
    };
};

dacfuncs.notification.semanticStyles = function (info) {
    const success = info && info.props && info.props.type === "success";
    return {
        root: {
            border: "2px dashed " + (
                success ? "var(--ant-color-success)" : "var(--ant-color-primary)"
            )
        },
        title: {
            color: success ? "var(--ant-color-success)" : "var(--ant-color-primary)"
        }
    };
};"""

TRIGGER_CALLBACK = """@app.callback(
    Output({"type": "notification-basic", "kind": ALL}, "n_notifications"),
    Input({"type": "notification-basic-button", "kind": ALL}, "n_clicks"),
    State({"type": "notification-basic", "kind": ALL}, "n_notifications"),
    prevent_initial_call=True,
)
def open_basic_notification(_, counts):
    triggered_kind = ctx.triggered_id["kind"]
    kinds = ["success", "info", "warning", "error"]
    return [
        (count or 0) + 1 if kind == triggered_kind else no_update
        for kind, count in zip(kinds, counts)
    ]
"""

DURATION_CALLBACK = """@app.callback(
    Output("notification-duration-default-notice", "n_notifications"),
    Output("notification-duration-persistent-notice", "n_notifications"),
    Input("notification-duration-default", "n_clicks"),
    Input("notification-duration-persistent", "n_clicks"),
    prevent_initial_call=True,
)
def open_duration_notification(default_clicks, persistent_clicks):
    if ctx.triggered_id == "notification-duration-default":
        return default_clicks, no_update
    return no_update, persistent_clicks
"""

ICON_ACTION_CALLBACK = """@app.callback(
    Output("notification-custom-icon-notice", "n_notifications"),
    Output("notification-custom-actions-notice", "n_notifications"),
    Input("notification-custom-icon", "n_clicks"),
    Input("notification-custom-actions", "n_clicks"),
    prevent_initial_call=True,
)
def open_custom_notification(icon_clicks, action_clicks):
    if ctx.triggered_id == "notification-custom-icon":
        return icon_clicks, no_update
    return no_update, action_clicks
"""

PLACEMENT_CALLBACK = """@app.callback(
    Output("notification-placement-notice", "placement"),
    Output("notification-placement-notice", "n_notifications"),
    Input("notification-placement-open", "n_clicks"),
    State("notification-placement-select", "value"),
    prevent_initial_call=True,
)
def open_placed_notification(n_clicks, placement):
    return placement, n_clicks
"""

UPDATE_CALLBACK = """@app.callback(
    Output("notification-update-notice", "title"),
    Output("notification-update-notice", "description"),
    Output("notification-update-notice", "n_notifications"),
    Input("notification-update-open", "n_clicks"),
    prevent_initial_call=True,
)
def update_notification(n_clicks):
    return (
        f"通知已更新 {n_clicks} 次",
        "相同 notificationKey 会更新现有通知，而不是创建新通知。",
        n_clicks,
    )
"""

STACK_CALLBACK = """@app.callback(
    Output("notification-stack-notice", "notificationKey"),
    Output("notification-stack-notice", "title"),
    Output("notification-stack-notice", "n_notifications"),
    Input("notification-stack-open", "n_clicks"),
    prevent_initial_call=True,
)
def open_stacked_notification(n_clicks):
    return f"stack-{n_clicks}", f"通知 {n_clicks}", n_clicks
"""

PROGRESS_CALLBACK = """@app.callback(
    Output("notification-progress-pause-notice", "n_notifications"),
    Output("notification-progress-continue-notice", "n_notifications"),
    Output("notification-progress-custom-notice", "n_notifications"),
    Input("notification-progress-pause", "n_clicks"),
    Input("notification-progress-continue", "n_clicks"),
    Input("notification-progress-custom", "n_clicks"),
    prevent_initial_call=True,
)
def open_progress_notification(pause_clicks, continue_clicks, custom_clicks):
    if ctx.triggered_id == "notification-progress-pause":
        return pause_clicks, no_update, no_update
    if ctx.triggered_id == "notification-progress-continue":
        return no_update, continue_clicks, no_update
    return no_update, no_update, custom_clicks
"""

STYLE_CALLBACK = """@app.callback(
    Output("notification-style-object-notice", "n_notifications"),
    Output("notification-style-function-notice", "n_notifications"),
    Input("notification-style-object", "n_clicks"),
    Input("notification-style-function", "n_clicks"),
    prevent_initial_call=True,
)
def open_styled_notification(object_clicks, function_clicks):
    if ctx.triggered_id == "notification-style-object":
        return object_clicks, no_update
    return no_update, function_clicks
"""

DESTROY_CALLBACK = """@app.callback(
    Output("notification-destroy-notice", "operation"),
    Output("notification-destroy-notice", "n_notifications"),
    Input("notification-destroy-open", "n_clicks"),
    Input("notification-destroy-close", "n_clicks"),
    State("notification-destroy-notice", "n_notifications"),
    prevent_initial_call=True,
)
def control_notification(open_clicks, _, count):
    if ctx.triggered_id == "notification-destroy-close":
        return "destroy", no_update
    return "open", (count or 0) + 1
"""

STATE_CALLBACK = """@app.callback(
    Output("notification-state-notice", "n_notifications"),
    Input("notification-state-open", "n_clicks"),
    prevent_initial_call=True,
)
def open_state_notification(n_clicks):
    return n_clicks


@app.callback(
    Output("notification-state-output", "code"),
    Input("notification-state-notice", "n_notifications"),
    Input("notification-state-notice", "n_clicks"),
    Input("notification-state-notice", "n_closes"),
)
def show_notification_state(notifications, clicks, closes):
    return (
        f"n_notifications={notifications or 0}\\n"
        f"n_clicks={clicks or 0}\\n"
        f"n_closes={closes or 0}"
    )
"""

DEMOS = (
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
        "自定义图标和操作",
        "通过 icon 和 actions 定制通知内容",
        icon_and_actions,
        python_callback=ICON_ACTION_CALLBACK,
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
        "使用相同 notificationKey 更新已经存在的通知",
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
        "通过对象或命名浏览器函数定制通知语义结构",
        semantic_style,
        javascript=NOTIFICATION_JS,
        python_callback=STYLE_CALLBACK,
    ),
    DemoSpec(
        "notification-destroy",
        "notification",
        "销毁通知",
        "通过 operation 和 notificationKey 主动销毁持久通知",
        destroy,
        python_callback=DESTROY_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "notification-dash-state",
        "notification",
        "Dash 状态回调",
        "分别监听通知打开、点击和关闭次数",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def _register_open_callbacks(app):
    @app.callback(
        Output({"type": "notification-basic", "kind": ALL}, "n_notifications"),
        Input({"type": "notification-basic-button", "kind": ALL}, "n_clicks"),
        State({"type": "notification-basic", "kind": ALL}, "n_notifications"),
        prevent_initial_call=True,
    )
    def open_basic_notification(_, counts):
        triggered_kind = ctx.triggered_id["kind"]
        kinds = ["success", "info", "warning", "error"]
        return [(count or 0) + 1 if kind == triggered_kind else no_update for kind, count in zip(kinds, counts)]

    @app.callback(
        Output("notification-duration-default-notice", "n_notifications"),
        Output("notification-duration-persistent-notice", "n_notifications"),
        Input("notification-duration-default", "n_clicks"),
        Input("notification-duration-persistent", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_duration_notification(default_clicks, persistent_clicks):
        if ctx.triggered_id == "notification-duration-default":
            return default_clicks, no_update
        return no_update, persistent_clicks

    @app.callback(
        Output("notification-custom-icon-notice", "n_notifications"),
        Output("notification-custom-actions-notice", "n_notifications"),
        Input("notification-custom-icon", "n_clicks"),
        Input("notification-custom-actions", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_custom_notification(icon_clicks, action_clicks):
        if ctx.triggered_id == "notification-custom-icon":
            return icon_clicks, no_update
        return no_update, action_clicks

    @app.callback(
        Output("notification-placement-notice", "placement"),
        Output("notification-placement-notice", "n_notifications"),
        Input("notification-placement-open", "n_clicks"),
        State("notification-placement-select", "value"),
        prevent_initial_call=True,
    )
    def open_placed_notification(n_clicks, selected_placement):
        return selected_placement, n_clicks


def _register_content_callbacks(app):
    @app.callback(
        Output("notification-update-notice", "title"),
        Output("notification-update-notice", "description"),
        Output("notification-update-notice", "n_notifications"),
        Input("notification-update-open", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_notification(n_clicks):
        return (
            f"通知已更新 {n_clicks} 次",
            "相同 notificationKey 会更新现有通知，而不是创建新通知。",
            n_clicks,
        )

    @app.callback(
        Output("notification-stack-notice", "notificationKey"),
        Output("notification-stack-notice", "title"),
        Output("notification-stack-notice", "n_notifications"),
        Input("notification-stack-open", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_stacked_notification(n_clicks):
        return f"stack-{n_clicks}", f"通知 {n_clicks}", n_clicks

    @app.callback(
        Output("notification-progress-pause-notice", "n_notifications"),
        Output("notification-progress-continue-notice", "n_notifications"),
        Output("notification-progress-custom-notice", "n_notifications"),
        Input("notification-progress-pause", "n_clicks"),
        Input("notification-progress-continue", "n_clicks"),
        Input("notification-progress-custom", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_progress_notification(pause_clicks, continue_clicks, custom_clicks):
        if ctx.triggered_id == "notification-progress-pause":
            return pause_clicks, no_update, no_update
        if ctx.triggered_id == "notification-progress-continue":
            return no_update, continue_clicks, no_update
        return no_update, no_update, custom_clicks

    @app.callback(
        Output("notification-style-object-notice", "n_notifications"),
        Output("notification-style-function-notice", "n_notifications"),
        Input("notification-style-object", "n_clicks"),
        Input("notification-style-function", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_styled_notification(object_clicks, function_clicks):
        if ctx.triggered_id == "notification-style-object":
            return object_clicks, no_update
        return no_update, function_clicks


def _register_state_callbacks(app):
    @app.callback(
        Output("notification-destroy-notice", "operation"),
        Output("notification-destroy-notice", "n_notifications"),
        Input("notification-destroy-open", "n_clicks"),
        Input("notification-destroy-close", "n_clicks"),
        State("notification-destroy-notice", "n_notifications"),
        prevent_initial_call=True,
    )
    def control_notification(_, __, count):
        if ctx.triggered_id == "notification-destroy-close":
            return "destroy", no_update
        return "open", (count or 0) + 1

    @app.callback(
        Output("notification-state-notice", "n_notifications"),
        Input("notification-state-open", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_state_notification(n_clicks):
        return n_clicks

    @app.callback(
        Output("notification-state-output", "code"),
        Input("notification-state-notice", "n_notifications"),
        Input("notification-state-notice", "n_clicks"),
        Input("notification-state-notice", "n_closes"),
    )
    def show_notification_state(notifications, clicks, closes):
        return f"n_notifications={notifications or 0}\nn_clicks={clicks or 0}\nn_closes={closes or 0}"


def register_callbacks(app):
    _register_open_callbacks(app)
    _register_content_callbacks(app)
    _register_state_callbacks(app)
