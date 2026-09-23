"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

from dash import Input, Output, Patch, State, ctx


async def simulate_openai_stream(prompt: str) -> AsyncIterator[str]:
    """Yield mock token deltas using the same async iteration shape as an OpenAI stream."""
    tokens = (
        f"主题：{prompt}\n\n",
        "Dash 4.5 开始支持原生流式回调。",
        "服务端只需定义 async def 生成器，",
        "每次 yield 都会立即推送到浏览器；",
        "yield Patch 时，客户端只应用增量变化。\n\n",
        "这种方式适合同一 Dash 应用中的模型输出、阶段性分析和实时日志，",
        "无需额外维护 SSE 路由。",
        "多个流还会共享浏览器连接，标签页关闭时自动取消对应任务。",
    )
    for token in tokens:
        await asyncio.sleep(0.08)
        yield token


def register_callbacks(app):  # noqa: C901 - keeps the page's related stream controls together
    @app.callback(
        Output("event-source-native-output", "children"),
        Input("event-source-native-start", "n_clicks"),
        State("event-source-native-input", "value"),
        State("event-source-native-stream-id", "data"),
        running=[
            (Output("event-source-native-start", "loading"), True, False),
            (Output("event-source-native-start", "disabled"), True, False),
            (Output("event-source-native-stop", "disabled"), False, True),
        ],
        prevent_initial_call=True,
    )
    async def stream_with_dash(_, prompt, stream_id):
        cancel_key = f"docs:event-source:{stream_id}:cancel"
        await ctx.shared_storage.adelete(cancel_key)
        try:
            yield ""
            async for token in simulate_openai_stream(prompt):
                if await ctx.shared_storage.aget(cancel_key, False):
                    return
                patch = Patch()
                patch += token
                yield patch
        finally:
            await ctx.shared_storage.adelete(cancel_key)

    @app.callback(
        Input("event-source-native-stop", "n_clicks"),
        State("event-source-native-stream-id", "data"),
        prevent_initial_call=True,
    )
    async def stop_stream(_, stream_id):
        await ctx.shared_storage.aset(
            f"docs:event-source:{stream_id}:cancel",
            True,
            ttl=300,
        )

    for prefix in ("event-source-get", "event-source-post"):
        outputs = [Output(prefix, "operation")]
        states = []
        if prefix.endswith("post"):
            outputs.append(Output(prefix, "body"))
            states.append(State("event-source-post-input", "value"))
        inputs: dict[str, Input | State] = {
            "start_clicks": Input(f"{prefix}-start", "n_clicks"),
            "stop_clicks": Input(f"{prefix}-stop", "n_clicks"),
        }
        if prefix.endswith("post"):
            inputs["message"] = states[0]

        @app.callback(
            *outputs,
            prevent_initial_call=True,
            inputs=inputs,
        )
        def control_stream(start_clicks, stop_clicks, message=None, _prefix=prefix):
            operation = "close" if ctx.triggered_id == f"{_prefix}-stop" else "open"
            if _prefix.endswith("post"):
                return operation, {"message": message or "POST SSE"}
            return operation

        @app.callback(
            Output(f"{prefix}-start", "loading"),
            Output(f"{prefix}-start", "disabled"),
            Output(f"{prefix}-stop", "disabled"),
            Input(prefix, "status"),
        )
        def update_stream_control(status):
            active = status in ("CONNECTING", "CONNECTED")
            return active, active, not active

        app.clientside_callback(
            """function (data) {
                const english = document.documentElement.lang === "en-us";
                const placeholder = english
                    ? "Generated content will appear here progressively."
                    : "生成内容将在这里逐步显示。";
                return data || placeholder;
            }""",
            Output(f"{prefix}-output", "children"),
            Input(prefix, "streamData"),
        )
