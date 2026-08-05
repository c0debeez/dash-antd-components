from __future__ import annotations

import time

from dash import ALL, Input, Output, State, ctx, html, no_update, set_props

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return dac.Space(
        [
            dac.Button("显示普通提示", id="message-basic-open", type="primary"),
            dac.Message(id="message-basic"),
        ]
    )


def duration():
    return dac.Space(
        [
            dac.Button("显示 10 秒", id="message-duration-long"),
            dac.Button("不自动关闭", id="message-duration-persistent"),
            dac.Message(id="message-duration", messageKey="message-duration"),
        ],
        wrap=True,
    )


def loading():
    return dac.Space(
        [
            dac.Button("开始加载", id="message-loading-open", type="primary"),
            dac.Message(
                id="message-loading",
                messageKey="message-loading",
            ),
        ]
    )


def types():
    labels = {
        "success": "成功",
        "error": "错误",
        "warning": "警告",
        "info": "信息",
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
            dac.Message(id="message-type"),
        ],
        wrap=True,
    )


def stack():
    return dac.Space(
        [
            dac.Button("连续添加提示", id="message-stack-open", type="primary"),
            dac.Message(
                id="message-stack",
                duration=6,
                maxCount=5,
                stack={"threshold": 3},
            ),
        ]
    )


def update():
    return dac.Space(
        [
            dac.Button("打开提示", id="message-update-open"),
            dac.Button("更新内容", id="message-update-content", type="primary"),
            dac.Message(
                id="message-update",
                messageKey="message-update-key",
                duration=0,
            ),
        ],
        wrap=True,
    )


def semantic_style():
    return dac.Space(
        [
            dac.Button("对象样式", id="message-style-object"),
            dac.Button("函数样式", id="message-style-function"),
            dac.Message(
                id="message-semantic-object",
                classNames={"content": "font-semibold"},
                styles={
                    "content": {
                        "border": "1px dashed var(--ant-color-primary)",
                        "borderRadius": "var(--ant-border-radius)",
                    }
                },
            ),
            dac.Message(
                id="message-semantic-function",
                classNames={"function": "message.semanticClassNames"},
                styles={"function": "message.semanticStyles"},
            ),
        ],
        wrap=True,
    )


def dash_state():
    return dac.Flex(
        [
            dac.Button("显示可交互提示", id="message-state-open", type="primary"),
            dac.Message(
                id="message-state",
                messageKey="message-state-key",
                duration=4,
            ),
            dac.Prism(
                "n_messages=0\nn_clicks=0\nn_closes=0",
                id="message-state-output",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


MESSAGE_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.message = dacfuncs.message || {};

dacfuncs.message.semanticClassNames = function () {
    return {
        content: "font-semibold"
    };
};

dacfuncs.message.semanticStyles = function () {
    return {
        content: {
            border: "1px dashed var(--ant-color-success)",
            borderRadius: "var(--ant-border-radius)",
            color: "var(--ant-color-success-text)"
        }
    };
};
"""

BASIC_CALLBACK = """
@app.callback(
    Output("message-basic", "content"),
    Output("message-basic", "n_messages"),
    Input("message-basic-open", "n_clicks"),
    State("message-basic", "n_messages"),
    prevent_initial_call=True,
)
def show_basic_message(_, count):
    return "Hello, Ant Design!", (count or 0) + 1
"""

DURATION_CALLBACK = """
@app.callback(
    Output("message-duration", "content"),
    Output("message-duration", "duration"),
    Output("message-duration", "n_messages"),
    Input("message-duration-long", "n_clicks"),
    Input("message-duration-persistent", "n_clicks"),
    State("message-duration", "n_messages"),
    prevent_initial_call=True,
)
def show_duration_message(_, __, count):
    persistent = ctx.triggered_id == "message-duration-persistent"
    return (
        "此提示需要手动关闭" if persistent else "此提示将在 10 秒后关闭",
        0 if persistent else 10,
        (count or 0) + 1,
    )
"""

LOADING_CALLBACK = """
@app.callback(
    Output("message-loading", "content"),
    Output("message-loading", "type"),
    Output("message-loading", "duration"),
    Output("message-loading", "n_messages"),
    Input("message-loading-open", "n_clicks"),
    State("message-loading", "n_messages"),
    prevent_initial_call=True,
)
def show_loading_message(_, count):
    count = count or 0
    set_props(
        "message-loading",
        {
            "content": "正在执行操作...",
            "type": "loading",
            "duration": 0,
            "n_messages": count + 1,
        },
    )
    time.sleep(1)
    return "加载完成", "success", 2, count + 2
"""

TYPE_CALLBACK = """
@app.callback(
    Output("message-type", "content"),
    Output("message-type", "type"),
    Output("message-type", "n_messages"),
    Input({"type": "message-type-button", "index": ALL}, "n_clicks"),
    State("message-type", "n_messages"),
    prevent_initial_call=True,
)
def show_typed_message(_, count):
    message_type = ctx.triggered_id["index"]
    labels = {
        "success": "操作成功",
        "error": "操作失败",
        "warning": "请注意",
        "info": "这是一条信息",
    }
    return labels[message_type], message_type, (count or 0) + 1
"""

STACK_CALLBACK = """
@app.callback(
    Output("message-stack", "content"),
    Output("message-stack", "n_messages"),
    Input("message-stack-open", "n_clicks"),
    prevent_initial_call=True,
)
def add_stacked_message(count):
    return f"第 {count} 条提示", count
"""

UPDATE_CALLBACK = """
@app.callback(
    Output("message-update", "content"),
    Output("message-update", "type"),
    Output("message-update", "n_messages"),
    Input("message-update-open", "n_clicks"),
    Input("message-update-content", "n_clicks"),
    State("message-update", "n_messages"),
    prevent_initial_call=True,
)
def update_message(_, __, count):
    updated = ctx.triggered_id == "message-update-content"
    return (
        "提示内容已更新" if updated else "正在处理...",
        "success" if updated else "loading",
        (count or 0) + 1,
    )
"""

STYLE_CALLBACK = """
@app.callback(
    Output("message-semantic-object", "content"),
    Output("message-semantic-object", "n_messages"),
    Output("message-semantic-function", "content"),
    Output("message-semantic-function", "n_messages"),
    Input("message-style-object", "n_clicks"),
    Input("message-style-function", "n_clicks"),
    State("message-semantic-object", "n_messages"),
    State("message-semantic-function", "n_messages"),
    prevent_initial_call=True,
)
def show_styled_message(_, __, object_count, function_count):
    if ctx.triggered_id == "message-style-object":
        return "对象语义样式", (object_count or 0) + 1, no_update, no_update
    return no_update, no_update, "函数语义样式", (function_count or 0) + 1
"""

STATE_CALLBACK = """
@app.callback(
    Output("message-state", "content"),
    Output("message-state", "n_messages"),
    Output("message-state-output", "code"),
    Input("message-state-open", "n_clicks"),
    Input("message-state", "n_clicks"),
    Input("message-state", "n_closes"),
    State("message-state", "n_messages"),
)
def show_message_state(open_clicks, message_clicks, closes, count):
    count = count or 0
    state = f"n_messages={count}\\nn_clicks={message_clicks or 0}\\nn_closes={closes or 0}"
    if ctx.triggered_id == "message-state-open":
        return "点击这条提示可更新状态", count + 1, state
    return no_update, no_update, state
"""

DEMOS = (
    DemoSpec(
        "message-basic",
        "message",
        "基本",
        "使用 Message 提供轻量的全局反馈",
        basic,
        python_callback=BASIC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "message-duration",
        "message",
        "自定义时长",
        "通过 duration 设置自动关闭时间，设为 0 时不自动关闭",
        duration,
        python_callback=DURATION_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "message-loading",
        "message",
        "加载中",
        "使用相同 messageKey 将加载提示更新为成功提示",
        loading,
        python_callback=LOADING_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "message-types",
        "message",
        "其他类型",
        "支持 success、error、warning 和 info 状态",
        types,
        python_callback=TYPE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "message-stack",
        "message",
        "堆叠",
        "提示数量超过阈值后折叠堆叠，并通过 maxCount 限制最大数量",
        stack,
        python_callback=STACK_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "message-update",
        "message",
        "更新提示",
        "使用相同 messageKey 原位更新提示内容",
        update,
        python_callback=UPDATE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "message-semantic-style",
        "message",
        "自定义语义结构的样式和类",
        "classNames 和 styles 支持对象或命名浏览器函数",
        semantic_style,
        javascript=MESSAGE_JS,
        python_callback=STYLE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "message-dash-state",
        "message",
        "Dash 状态回调",
        "区分提示触发、点击和关闭事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):  # noqa: C901
    @app.callback(
        Output("message-basic", "content"),
        Output("message-basic", "n_messages"),
        Input("message-basic-open", "n_clicks"),
        State("message-basic", "n_messages"),
        prevent_initial_call=True,
    )
    def show_basic_message(_, count):
        return "Hello, Ant Design!", (count or 0) + 1

    @app.callback(
        Output("message-duration", "content"),
        Output("message-duration", "duration"),
        Output("message-duration", "n_messages"),
        Input("message-duration-long", "n_clicks"),
        Input("message-duration-persistent", "n_clicks"),
        State("message-duration", "n_messages"),
        prevent_initial_call=True,
    )
    def show_duration_message(_, __, count):
        persistent = ctx.triggered_id == "message-duration-persistent"
        return (
            "此提示需要手动关闭" if persistent else "此提示将在 10 秒后关闭",
            0 if persistent else 10,
            (count or 0) + 1,
        )

    @app.callback(
        Output("message-loading", "content"),
        Output("message-loading", "type"),
        Output("message-loading", "duration"),
        Output("message-loading", "n_messages"),
        Input("message-loading-open", "n_clicks"),
        State("message-loading", "n_messages"),
        prevent_initial_call=True,
    )
    def show_loading_message(_, count):
        count = count or 0
        set_props(
            "message-loading",
            {
                "content": "正在执行操作...",
                "type": "loading",
                "duration": 0,
                "n_messages": count + 1,
            },
        )
        time.sleep(1)
        return "加载完成", "success", 2, count + 2

    @app.callback(
        Output("message-type", "content"),
        Output("message-type", "type"),
        Output("message-type", "n_messages"),
        Input({"type": "message-type-button", "index": ALL}, "n_clicks"),
        State("message-type", "n_messages"),
        prevent_initial_call=True,
    )
    def show_typed_message(_, count):
        message_type = ctx.triggered_id["index"]
        labels = {
            "success": "操作成功",
            "error": "操作失败",
            "warning": "请注意",
            "info": "这是一条信息",
        }
        return labels[message_type], message_type, (count or 0) + 1

    @app.callback(
        Output("message-stack", "content"),
        Output("message-stack", "n_messages"),
        Input("message-stack-open", "n_clicks"),
        prevent_initial_call=True,
    )
    def add_stacked_message(count):
        return f"第 {count} 条提示", count

    @app.callback(
        Output("message-update", "content"),
        Output("message-update", "type"),
        Output("message-update", "n_messages"),
        Input("message-update-open", "n_clicks"),
        Input("message-update-content", "n_clicks"),
        State("message-update", "n_messages"),
        prevent_initial_call=True,
    )
    def update_message(_, __, count):
        updated = ctx.triggered_id == "message-update-content"
        return (
            "提示内容已更新" if updated else "正在处理...",
            "success" if updated else "loading",
            (count or 0) + 1,
        )

    @app.callback(
        Output("message-semantic-object", "content"),
        Output("message-semantic-object", "n_messages"),
        Output("message-semantic-function", "content"),
        Output("message-semantic-function", "n_messages"),
        Input("message-style-object", "n_clicks"),
        Input("message-style-function", "n_clicks"),
        State("message-semantic-object", "n_messages"),
        State("message-semantic-function", "n_messages"),
        prevent_initial_call=True,
    )
    def show_styled_message(_, __, object_count, function_count):
        if ctx.triggered_id == "message-style-object":
            return "对象语义样式", (object_count or 0) + 1, no_update, no_update
        return no_update, no_update, "函数语义样式", (function_count or 0) + 1

    @app.callback(
        Output("message-state", "content"),
        Output("message-state", "n_messages"),
        Output("message-state-output", "code"),
        Input("message-state-open", "n_clicks"),
        Input("message-state", "n_clicks"),
        Input("message-state", "n_closes"),
        State("message-state", "n_messages"),
    )
    def show_message_state(open_clicks, message_clicks, closes, count):
        count = count or 0
        state = f"n_messages={count}\nn_clicks={message_clicks or 0}\nn_closes={closes or 0}"
        if ctx.triggered_id == "message-state-open":
            return "点击这条提示可更新状态", count + 1, state
        return no_update, no_update, state
