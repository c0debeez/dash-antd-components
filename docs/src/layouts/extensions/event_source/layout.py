from __future__ import annotations

import dash_antd_components as dac

from ...spec import DemoSpec

STREAM_OUTPUT_STYLE = {
    "minHeight": 120,
    "marginBottom": 0,
    "padding": 16,
    "whiteSpace": "pre-wrap",
    "border": "1px solid var(--ant-color-border-secondary)",
    "borderRadius": "var(--ant-border-radius-lg)",
    "background": "var(--ant-color-fill-quaternary)",
}


def stream_controls(prefix):
    return dac.Space(
        [
            dac.Button(
                "开始生成",
                id=f"{prefix}-control",
                type="primary",
                icon=dac.Icon(icon="play-circle-outlined"),
            ),
        ],
        wrap=True,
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


GET_CALLBACK = """import asyncio

from fastapi.responses import StreamingResponse


@app.server.get("/api/event-source-get")
async def event_source_get():
    answer = "Server-Sent Events 适合逐字生成、进度通知和实时日志。"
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
    Input("event-source-get-control", "n_clicks"),
    State("event-source-get", "status"),
    prevent_initial_call=True,
)
def control_get_stream(_, status):
    return "close" if status in ("CONNECTING", "CONNECTED") else "open"


@app.callback(
    Output("event-source-get-control", "children"),
    Output("event-source-get-control", "icon"),
    Input("event-source-get", "status"),
    State("usage-preferences", "data"),
)
def update_get_control(status, preferences):
    active = status in ("CONNECTING", "CONNECTED")
    english = (preferences or {}).get("locale") == "en-us"
    return (
        ("Stop generating" if active else "Start generating")
        if english
        else ("停止生成" if active else "开始生成"),
        dac.Icon(icon="stop-outlined" if active else "play-circle-outlined"),
    )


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

from fastapi.responses import StreamingResponse
from pydantic import BaseModel


class StreamRequest(BaseModel):
    message: str = "请总结这段内容"


@app.server.post("/api/event-source-post")
async def event_source_post(payload: StreamRequest):
    prompt = payload.message
    answer = f"关于“{prompt}”，流式响应可以更快呈现首批内容并持续反馈生成进度。"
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
    Input("event-source-post-control", "n_clicks"),
    State("event-source-post", "status"),
    State("event-source-post-input", "value"),
    prevent_initial_call=True,
)
def control_post_stream(_, status, message):
    operation = "close" if status in ("CONNECTING", "CONNECTED") else "open"
    return operation, {"message": message or "请总结这段内容"}


@app.callback(
    Output("event-source-post-control", "children"),
    Output("event-source-post-control", "icon"),
    Input("event-source-post", "status"),
    State("usage-preferences", "data"),
)
def update_post_control(status, preferences):
    active = status in ("CONNECTING", "CONNECTED")
    english = (preferences or {}).get("locale") == "en-us"
    return (
        ("Stop generating" if active else "Start generating")
        if english
        else ("停止生成" if active else "开始生成"),
        dac.Icon(icon="stop-outlined" if active else "play-circle-outlined"),
    )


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
