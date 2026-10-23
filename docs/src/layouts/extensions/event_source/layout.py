from __future__ import annotations

import dash_antd_components as dac

from ...spec import DemoSpec

STREAM_OUTPUT_STYLE = {
    "minHeight": 168,
    "maxHeight": 320,
    "marginBottom": 0,
    "padding": "18px 20px",
    "whiteSpace": "pre-wrap",
    "overflowY": "auto",
    "lineHeight": 1.8,
    "border": "1px solid var(--ant-color-border-secondary)",
    "borderRadius": "var(--ant-border-radius-lg)",
    "background": "linear-gradient(135deg, var(--ant-color-fill-quaternary), var(--ant-color-bg-container))",
    "boxShadow": "var(--ant-box-shadow-tertiary)",
}
STREAM_CONTROLS_STYLE = {
    "padding": "10px 12px",
    "border": "1px solid var(--ant-color-border-secondary)",
    "borderRadius": "var(--ant-border-radius-lg)",
    "background": "var(--ant-color-fill-quaternary)",
}


def stream_controls(prefix):
    return dac.Space(
        [
            dac.Button(
                "开始生成",
                id=f"{prefix}-start",
                type="primary",
                icon=dac.Icon(icon="play-circle-filled"),
            ),
            dac.Button(
                "停止生成",
                id=f"{prefix}-stop",
                type="primary",
                danger=True,
                disabled=True,
                icon=dac.Icon(icon="stop-filled"),
            ),
        ],
        wrap=True,
        style=STREAM_CONTROLS_STYLE,
    )


def native_stream():
    return dac.Flex(
        [
            dac.Input(
                id="event-source-native-input",
                value="请说明何时应使用 Dash 流式回调",
                style={"width": "min(100%, 520px)"},
            ),
            stream_controls("event-source-native"),
            dac.Paragraph(
                id="event-source-native-output",
                style=STREAM_OUTPUT_STYLE,
            ),
        ],
        vertical=True,
        gap="medium",
    )


def get_stream():
    return dac.Flex(
        [
            dac.Text("请简要介绍 Server-Sent Events 的用途", strong=True),
            stream_controls("event-source-get"),
            dac.EventSource(
                id="event-source-get",
                url="/api/event-source-get",
                immediate=False,
                streamDataThrottle=50,
                messageThrottle=100,
                streamDataMaxLength=20000,
            ),
            dac.Paragraph(
                "生成内容将在这里逐步显示。",
                id="event-source-get-output",
                style=STREAM_OUTPUT_STYLE,
            ),
        ],
        vertical=True,
        gap="medium",
    )


def post_stream():
    return dac.Flex(
        [
            dac.Input(
                id="event-source-post-input",
                value="请总结实时流式传输对生成式应用的价值",
                style={"width": "min(100%, 520px)"},
            ),
            stream_controls("event-source-post"),
            dac.EventSource(
                id="event-source-post",
                url="/api/event-source-post",
                method="POST",
                headers={"X-Example": "event-source"},
                body={"message": "请总结实时流式传输对生成式应用的价值"},
                immediate=False,
                streamDataThrottle=50,
                messageThrottle=100,
                streamDataMaxLength=20000,
            ),
            dac.Paragraph(
                "生成内容将在这里逐步显示。",
                id="event-source-post-output",
                style=STREAM_OUTPUT_STYLE,
            ),
        ],
        vertical=True,
        gap="medium",
    )


NATIVE_CALLBACK = """import asyncio
from collections.abc import AsyncIterator

from dash import Input, Output, State, ctx, set_props


async def simulate_openai_stream(prompt: str, locale="zh-cn") -> AsyncIterator[str]:
    if locale == "en-us":
        tokens = (
            f"Topic: {prompt}\\n\\n",
            "Dash WebSocket callbacks can stream content in segments.",
            "The server updates the output with set_props, ",
            "and the browser displays each new segment immediately.\\n\\n",
            "This works for model output, staged analysis, and live logs in one Dash app, ",
            "without a separate SSE route.",
            "The task ends when you stop it or close the tab.",
        )
    else:
        tokens = (
            f"主题：{prompt}\\n\\n",
            "Dash WebSocket 回调可以逐段推送内容。",
            "服务端通过 set_props 更新输出，",
            "浏览器会立即显示新内容。\\n\\n",
            "这种方式适合同一 Dash 应用中的模型输出、阶段性分析和实时日志，",
            "无需额外维护 SSE 路由。",
            "停止按钮或标签页关闭时，生成任务会结束。",
        )
    for token in tokens:
        await asyncio.sleep(0.08)
        yield token


@app.callback(
    Input("event-source-native-start", "n_clicks"),
    State("event-source-native-input", "value"),
    State("event-source-native-stop", "n_clicks"),
    State("locale", "data"),
    websocket=True,
    running=[
        (Output("event-source-native-start", "loading"), True, False),
        (Output("event-source-native-start", "disabled"), True, False),
        (Output("event-source-native-stop", "disabled"), False, True),
    ],
    prevent_initial_call=True,
)
async def stream_with_dash(_, prompt, stop_clicks, locale):
    websocket = ctx.websocket
    output = ""
    set_props("event-source-native-output", {"children": output})
    async for token in simulate_openai_stream(prompt or "", locale):
        if websocket and (
            websocket.is_shutdown
            or (await websocket.get_prop("event-source-native-stop", "n_clicks") or 0)
            != (stop_clicks or 0)
        ):
            break
        output += token
        set_props("event-source-native-output", {"children": output})
"""


GET_CALLBACK = """import asyncio

from dash import ctx
from fastapi.responses import StreamingResponse


@app.server.get("/api/event-source-get")
async def event_source_get():
    answer = (
        "Server-Sent Events 会建立一条由服务端持续推送的 HTTP 连接，"
        "适合大模型逐字生成、后台任务进度、构建日志和行情更新。"
        "事件名与递增 ID 还能帮助客户端分类处理并在断线重连后恢复位置。"
    )
    async def generate():
        for index in range(0, len(answer), 8):
            yield f"data: {answer[index:index + 8]}\\n\\n"
            await asyncio.sleep(0.08)
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"},
    )


@app.callback(
    Output("event-source-get", "operation"),
    Input("event-source-get-start", "n_clicks"),
    Input("event-source-get-stop", "n_clicks"),
    prevent_initial_call=True,
)
def control_get_stream(_, __):
    return "close" if ctx.triggered_id == "event-source-get-stop" else "open"


@app.callback(
    Output("event-source-get-start", "loading"),
    Output("event-source-get-start", "disabled"),
    Output("event-source-get-stop", "disabled"),
    Input("event-source-get", "status"),
)
def update_get_control(status):
    active = status in ("CONNECTING", "CONNECTED")
    return active, active, not active


app.clientside_callback(
    '''function (data) {
        const english = document.documentElement.lang === "en-us";
        const placeholder = english
            ? "Generated content will appear here progressively."
            : "生成内容将在这里逐步显示。";
        return data || placeholder;
    }''',
    Output("event-source-get-output", "children"),
    Input("event-source-get", "streamData"),
)
"""


POST_CALLBACK = """import asyncio

from dash import ctx
from fastapi.responses import StreamingResponse
from pydantic import BaseModel


class StreamRequest(BaseModel):
    message: str = "请总结这段内容"


@app.server.post("/api/event-source-post")
async def event_source_post(payload: StreamRequest):
    prompt = payload.message
    answer = (
        f"主题：{prompt}\\n\\n"
        "POST 流允许请求携带结构化提示词、鉴权信息和上下文。"
        "服务端可以尽快返回首批内容，再持续发送分析步骤与最终结论。\\n\\n"
        "生产环境中应关闭代理缓冲、发送心跳，并为重试设计幂等处理。"
    )
    async def generate():
        for index in range(0, len(answer), 8):
            yield f"data: {answer[index:index + 8]}\\n\\n"
            await asyncio.sleep(0.08)
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"},
    )


@app.callback(
    Output("event-source-post", "operation"),
    Output("event-source-post", "body"),
    Input("event-source-post-start", "n_clicks"),
    Input("event-source-post-stop", "n_clicks"),
    State("event-source-post-input", "value"),
    prevent_initial_call=True,
)
def control_post_stream(_, __, message):
    operation = "close" if ctx.triggered_id == "event-source-post-stop" else "open"
    return operation, {"message": message or "请总结这段内容"}


@app.callback(
    Output("event-source-post-start", "loading"),
    Output("event-source-post-start", "disabled"),
    Output("event-source-post-stop", "disabled"),
    Input("event-source-post", "status"),
)
def update_post_control(status):
    active = status in ("CONNECTING", "CONNECTED")
    return active, active, not active


app.clientside_callback(
    '''function (data) {
        const english = document.documentElement.lang === "en-us";
        const placeholder = english
            ? "Generated content will appear here progressively."
            : "生成内容将在这里逐步显示。";
        return data || placeholder;
    }''',
    Output("event-source-post-output", "children"),
    Input("event-source-post", "streamData"),
)
"""


DEMOS = (
    DemoSpec(
        "event-source-native",
        "event-source",
        "Dash WebSocket 流式回调",
        "使用 Dash WebSocket 回调和 set_props 逐段更新内容，支持停止生成。",
        native_stream,
        python_callback=NATIVE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "event-source-get",
        "event-source",
        "基础流式生成",
        "使用浏览器原生 EventSource 接收模拟 LLM 的 GET SSE 增量内容。",
        get_stream,
        python_callback=GET_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "event-source-post",
        "event-source",
        "提示词生成",
        "通过 POST 提交提示词，并使用 fetch 流逐步显示模拟 LLM 回答。",
        post_stream,
        python_callback=POST_CALLBACK,
        source="dash",
    ),
)
