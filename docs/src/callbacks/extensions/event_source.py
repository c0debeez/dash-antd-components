"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

from dash import Input, Output, State, ctx, set_props

from ...utils.i18n import normalize_locale


async def simulate_openai_stream(prompt: str, locale="zh-cn") -> AsyncIterator[str]:
    """Yield mock token deltas using the same async iteration shape as an OpenAI stream."""
    if normalize_locale(locale) == "en-us":
        tokens = (
            f"Topic: {prompt}\n\n",
            "Dash WebSocket callbacks can stream content in segments.",
            "The server updates the output with set_props, ",
            "and the browser displays each new segment immediately.\n\n",
            "This works for model output, staged analysis, and live logs in one Dash app, ",
            "without a separate SSE route.",
            "The task ends when you stop it or close the tab.",
        )
    else:
        tokens = (
            f"主题：{prompt}\n\n",
            "Dash WebSocket 回调可以逐段推送内容。",
            "服务端通过 set_props 更新输出，",
            "浏览器会立即显示新内容。\n\n",
            "这种方式适合同一 Dash 应用中的模型输出、阶段性分析和实时日志，",
            "无需额外维护 SSE 路由。",
            "停止按钮或标签页关闭时，生成任务会结束。",
        )
    for token in tokens:
        await asyncio.sleep(0.08)
        yield token


def register_callbacks(app):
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
                or (await websocket.get_prop("event-source-native-stop", "n_clicks") or 0) != (stop_clicks or 0)
            ):
                break
            output += token
            set_props("event-source-native-output", {"children": output})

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
