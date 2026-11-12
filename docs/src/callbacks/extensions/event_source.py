"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

from dash import Input, Output, Patch, State, ctx

from ...utils.i18n import normalize_locale

STREAM_BATCH_CLIENTSIDE_CALLBACK = """function (messages) {
    if (!messages || !messages.length) return dash_clientside.no_update;
    const patch = new dash_clientside.Patch();
    // Each response from the example server starts at event ID 1.
    if (messages.some(message => message.id === '1')) patch.assign([], '');
    return patch.add([], messages.map(message => message.data || '').join('')).build();
}"""


async def simulate_openai_stream(prompt: str, locale="zh-cn") -> AsyncIterator[str]:
    """Yield mock token deltas using the same async iteration shape as an OpenAI stream."""
    if normalize_locale(locale) == "en-us":
        tokens = (
            f"Topic: {prompt}\n\n",
            "Dash streaming callbacks can deliver content in segments.",
            "The async generator yields output updates, ",
            "and the browser displays each new segment immediately.\n\n",
            "This works for model output, staged analysis, and live logs in one Dash app, ",
            "without a separate SSE route.",
            "Closing the tab cancels unfinished streaming callbacks.",
        )
    else:
        tokens = (
            f"主题：{prompt}\n\n",
            "Dash 流式回调可以逐段推送内容。",
            "服务端通过异步生成器 yield 更新输出，",
            "浏览器会立即显示新内容。\n\n",
            "这种方式适合同一 Dash 应用中的模型输出、阶段性分析和实时日志，",
            "无需额外维护 SSE 路由。",
            "关闭标签页会取消尚未完成的流式回调。",
        )
    for token in tokens:
        await asyncio.sleep(0.08)
        yield token


def register_callbacks(app):
    @app.callback(
        Output("event-source-native-output", "children"),
        Input("event-source-native-start", "n_clicks"),
        State("event-source-native-input", "value"),
        State("locale", "data"),
        running=[
            (Output("event-source-native-start", "loading"), True, False),
            (Output("event-source-native-start", "disabled"), True, False),
        ],
        prevent_initial_call=True,
    )
    async def stream_with_dash(_, prompt, locale):
        yield ""
        async for token in simulate_openai_stream(prompt or "", locale):
            patch = Patch()
            patch += token
            yield patch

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
            STREAM_BATCH_CLIENTSIDE_CALLBACK,
            Output(f"{prefix}-output", "children"),
            Input(prefix, "messages"),
        )
