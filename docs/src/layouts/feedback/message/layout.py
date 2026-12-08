from __future__ import annotations

import uuid
from inspect import getsource

from dash import dcc

import dash_antd_components as dac

from ...spec import DemoSpec

LOADING_MESSAGE_KEY = str(uuid.uuid4())
UPDATE_MESSAGE_KEY = str(uuid.uuid4())


def basic():
    return dac.Space(
        [
            dac.Button("显示普通提示", id="message-basic-open", type="primary"),
            dac.Fragment(id="message-basic"),
        ]
    )


def duration():
    return dac.Space(
        [
            dac.Button("显示 10 秒", id="message-duration-long"),
            dac.Fragment(id="message-duration"),
        ]
    )


def loading():
    return dac.Space(
        [
            dac.Button("显示加载提示", id="message-loading-open"),
            dac.Fragment(id="message-loading"),
            dcc.Interval(
                id="message-loading-timer",
                interval=2_500,
                max_intervals=1,
                n_intervals=0,
                disabled=True,
            ),
        ]
    )


def types():
    labels = {
        "success": "成功",
        "error": "错误",
        "warning": "警告",
    }
    return dac.Space(
        [
            *[
                dac.Button(
                    label,
                    id={"type": "message-type-button", "index": message_type},
                )
                for message_type, label in labels.items()
            ],
            dac.Fragment(id="message-type"),
        ],
        wrap=True,
    )


def global_config():
    return dac.App(
        dac.Space(
            [
                dac.Button("连续添加提示", id="message-config-open", type="primary"),
                dac.Button("销毁全部", id="message-config-destroy"),
                dac.Message(
                    id="message-config-notice",
                    duration=0,
                    type="success",
                ),
            ],
            wrap=True,
        ),
        message={
            "maxCount": 3,
            "rtl": False,
            "stack": {"threshold": 2},
            "top": 64,
        },
    )


def stack():
    return dac.App(
        dac.Flex(
            [
                dac.Space(
                    [
                        "启用：",
                        dac.Switch(id="message-stack-enabled", checked=True),
                        "阈值：",
                        dac.InputNumber(id="message-stack-threshold", value=3, min=1, max=10, precision=0),
                    ]
                ),
                dac.Space(
                    [
                        dac.Button("连续添加提示", id="message-stack-open", type="primary"),
                        dac.Button("销毁全部", id="message-stack-destroy"),
                        dac.Fragment(id="message-stack"),
                        dac.Fragment(id="message-stack-command"),
                    ]
                ),
            ],
            vertical=True,
            gap="middle",
            align="start",
        ),
        id="message-stack-app",
        message={"stack": {"threshold": 3}},
    )


def update():
    return dac.Space(
        [
            dac.Button("打开并更新提示", id="message-update-open", type="primary"),
            dac.Fragment(id="message-update"),
            dcc.Interval(id="message-update-timer", interval=1_000, max_intervals=1, n_intervals=0, disabled=True),
        ],
        wrap=True,
    )


def sequence():
    return dac.Space(
        [
            dac.Button("依次显示提示", id="message-sequence-open"),
            dac.Message(id="message-sequence-notice", duration=1.5, n_close=0),
            dcc.Store(id="message-sequence-step", data=0),
        ]
    )


def standalone():
    return dac.Space(
        [
            dac.Button("独立显示提示", id="message-standalone-open"),
            dac.Fragment(id="message-standalone-output"),
        ]
    )


def message_styles(message_type):
    styles = {
        "root": {
            "backgroundColor": "#f6ffed",
            "border": "2px solid #95de64",
            "borderRadius": 16,
            "boxShadow": "4px 4px 0 #d9f7be",
        },
        "icon": {"color": "#237804"},
        "title": {"color": "#237804", "fontWeight": 600},
    }
    if message_type == "error":
        styles["root"].update(
            backgroundColor="#fff2f0",
            borderColor="#ffccc7",
            boxShadow="4px 4px 0 #ffccc7",
        )
        styles["icon"]["color"] = "#cf1322"
        styles["title"]["color"] = "#cf1322"
    return styles


def semantic_style():
    return dac.Space(
        [
            dac.Button("对象样式", id="message-style-object"),
            dac.Button("Python 样式", id="message-style-python", type="primary"),
            dac.Fragment(id="message-semantic-object"),
            dac.Fragment(id="message-semantic-python"),
        ],
        wrap=True,
    )


BASIC_CALLBACK = """
import uuid

@app.callback(
    Output("message-basic", "children"),
    Input("message-basic-open", "n_clicks"),
    prevent_initial_call=True,
)
def show_basic_message(n_clicks):
    return dac.Message("Hello, Ant Design!", type="info", key=str(uuid.uuid4()))
"""

DURATION_CALLBACK = """
import uuid

@app.callback(
    Output("message-duration", "children"),
    Input("message-duration-long", "n_clicks"),
    prevent_initial_call=True,
)
def show_duration_message(n_clicks):
    return dac.Message(
        "这是一条成功提示，将在 10 秒后关闭",
        type="success",
        duration=10,
        key=str(uuid.uuid4()),
    )
"""

LOADING_CALLBACK = """
import uuid

LOADING_MESSAGE_KEY = str(uuid.uuid4())

@app.callback(
    Output("message-loading", "children"),
    Output("message-loading-timer", "disabled"),
    Output("message-loading-timer", "n_intervals"),
    Input("message-loading-open", "n_clicks"),
    prevent_initial_call=True,
)
def show_loading_message(n_clicks):
    return (
        dac.Message(
            "正在执行操作...",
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
"""

TYPE_CALLBACK = """
import uuid

@app.callback(
    Output("message-type", "children"),
    Input({"type": "message-type-button", "index": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def show_typed_message(clicks):
    message_type = ctx.triggered_id["index"]
    labels = {
        "success": "操作成功",
        "error": "操作失败",
        "warning": "请注意",
    }
    return dac.Message(labels[message_type], type=message_type, key=str(uuid.uuid4()))
"""

CONFIG_CALLBACK = """
@app.callback(
    Output("message-config-notice", "content"),
    Output("message-config-notice", "operation"),
    Input("message-config-open", "n_clicks"),
    Input("message-config-destroy", "n_clicks"),
    prevent_initial_call=True,
)
def configure_message(open_clicks, destroy_clicks):
    if ctx.triggered_id == "message-config-destroy":
        return no_update, "destroy"
    return f"第 {open_clicks} 条配置提示", None
"""

STACK_CALLBACK = """
import uuid

@app.callback(
    Output("message-stack", "children"),
    Output("message-stack-command", "children"),
    Input("message-stack-open", "n_clicks"),
    Input("message-stack-destroy", "n_clicks"),
    State("message-stack", "children"),
    prevent_initial_call=True,
)
def update_stacked_messages(count, destroy_clicks, children):
    if ctx.triggered_id == "message-stack-destroy":
        return [], dac.Message(operation="destroy")
    notices = children if isinstance(children, list) else ([] if children is None else [children])
    return (
        [
            *notices,
            dac.Message(
                f"第 {count} 条堆叠提示" if count % 2 else f"第 {count} 条内容稍长的堆叠提示",
                type="info",
                duration=0,
                key=str(uuid.uuid4()),
            ),
        ],
        no_update,
    )
"""

STACK_CONFIG_CALLBACK = """
@app.callback(
    Output("message-stack-app", "message"),
    Input("message-stack-enabled", "checked"),
    Input("message-stack-threshold", "value"),
)
def configure_message_stack(enabled, threshold):
    return {"stack": {"threshold": int(threshold or 1)} if enabled else False}
"""

UPDATE_CALLBACK = """
import uuid

UPDATE_MESSAGE_KEY = str(uuid.uuid4())

@app.callback(
    Output("message-update", "children"),
    Output("message-update-timer", "disabled"),
    Output("message-update-timer", "n_intervals"),
    Input("message-update-open", "n_clicks"),
    State("locale", "data"),
    prevent_initial_call=True,
)
def start_message_update(n_clicks, locale):
    return (
        dac.Message(localize_component("正在处理...", locale), type="loading", key=UPDATE_MESSAGE_KEY),
        False,
        0,
    )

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
"""

SEQUENCE_CALLBACK = """
@app.callback(
    Output("message-sequence-notice", "content"),
    Output("message-sequence-notice", "type"),
    Output("message-sequence-step", "data"),
    Output("message-sequence-open", "disabled"),
    Input("message-sequence-open", "n_clicks"),
    Input("message-sequence-notice", "n_close"),
    State("message-sequence-step", "data"),
    prevent_initial_call=True,
)
def advance_message_sequence(clicks, closes, step):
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
    return content, kind, step, step != 0
"""

STANDALONE_CALLBACK = """
@app.callback(
    Output("message-standalone-output", "children"),
    Input("message-standalone-open", "n_clicks"),
    prevent_initial_call=True,
)
def open_standalone(clicks):
    return dac.Message("Hello, Ant Design!", type="info", config={}, key=f"standalone-{clicks}")
"""

STYLE_CALLBACK = """
import uuid

@app.callback(
    Output("message-semantic-object", "children"),
    Output("message-semantic-python", "children"),
    Input("message-style-object", "n_clicks"),
    Input("message-style-python", "n_clicks"),
    prevent_initial_call=True,
)
def show_styled_message(object_clicks, function_clicks):
    if ctx.triggered_id == "message-style-object":
        return dac.Message(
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
        ), no_update
    return no_update, dac.Message(
        "This is a message with Python styles",
        type="error",
        styles=message_styles("error"),
        key=str(uuid.uuid4()),
    )
"""

STYLE_CALLBACK = f"{getsource(message_styles)}\n{STYLE_CALLBACK}"

DEMOS = (
    DemoSpec(
        "message-basic",
        "message",
        "基本",
        "回调向 Fragment.children 返回 Message 后立即显示全局反馈",
        basic,
        python_callback=BASIC_CALLBACK,
    ),
    DemoSpec(
        "message-duration",
        "message",
        "自定义时长",
        "将默认显示时长从 3 秒调整为 10 秒",
        duration,
        python_callback=DURATION_CALLBACK,
    ),
    DemoSpec(
        "message-loading",
        "message",
        "加载中",
        "显示全局加载提示，并在异步操作完成后销毁",
        loading,
        python_callback=LOADING_CALLBACK,
    ),
    DemoSpec(
        "message-types",
        "message",
        "其他类型",
        "展示 success、error 和 warning 状态",
        types,
        python_callback=TYPE_CALLBACK,
    ),
    DemoSpec(
        "message-config",
        "message",
        "全局配置",
        "通过 dac.App.message 配置共享 Message 实例的最大数量、堆叠阈值、方向和顶部距离",
        global_config,
        python_callback=CONFIG_CALLBACK,
    ),
    DemoSpec(
        "message-stack",
        "message",
        "堆叠",
        "提示数量超过阈值后折叠堆叠；所有提示共享 dac.App 的 Message 实例",
        stack,
        python_callback=f"{STACK_CONFIG_CALLBACK}\n{STACK_CALLBACK}",
    ),
    DemoSpec(
        "message-update",
        "message",
        "更新提示",
        "相同 key 会将加载提示原位更新为成功提示，而不同 key 或省略 key 会创建独立提示",
        update,
        python_callback=UPDATE_CALLBACK,
    ),
    DemoSpec(
        "message-sequence",
        "message",
        "顺序提示",
        "使用 n_close 对应 Ant Design onClose，在上一条关闭后显示下一条",
        sequence,
        python_callback=SEQUENCE_CALLBACK,
        python_preamble="from dash.exceptions import PreventUpdate",
    ),
    DemoSpec(
        "message-semantic-style",
        "message",
        "自定义语义结构样式",
        "在 Python 中根据提示类型计算 styles 字典，再通过 Dash 回调显示提示。",
        semantic_style,
        python_callback=STYLE_CALLBACK,
    ),
    DemoSpec(
        "message-standalone",
        "message",
        "独立提示",
        "用独立 Message 实例演示静态提示的效果，不调用 React 静态方法。",
        standalone,
        python_callback=STANDALONE_CALLBACK,
    ),
)
