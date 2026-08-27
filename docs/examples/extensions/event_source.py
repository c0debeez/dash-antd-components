from __future__ import annotations

import json

from dash import Input, Output, State, ctx

import dash_antd_components as dac

from ..spec import DemoSpec


def _controls(prefix):
    return dac.Space(
        [
            dac.Button("连接", id=f"{prefix}-open", type="primary"),
            dac.Button("断开", id=f"{prefix}-close"),
        ],
        wrap=True,
    )


def get_stream():
    return dac.Flex(
        [
            _controls("event-source-get"),
            dac.EventSource(
                id="event-source-get",
                url="/api/examples/event-source-get",
                immediate=False,
                streamDataThrottle=50,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism("DISCONNECTED", id="event-source-get-output", language="json", theme="system"),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def post_stream():
    return dac.Flex(
        [
            dac.Input(id="event-source-post-input", value="Dash POST SSE", style={"maxWidth": 360}),
            _controls("event-source-post"),
            dac.EventSource(
                id="event-source-post",
                url="/api/examples/event-source-post",
                method="POST",
                headers={"X-Example": "event-source"},
                body={"message": "Dash POST SSE"},
                immediate=False,
                streamDataThrottle=50,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism("DISCONNECTED", id="event-source-post-output", language="json", theme="system"),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
    )


GET_CALLBACK = """@app.server.get("/api/examples/event-source-get")
def event_source_get():
    def generate():
        for index in range(1, 4):
            yield f"id: {index}\\ndata: GET message {index}\\n\\n"
            time.sleep(0.15)
    return Response(generate(), headers={
        "Content-Type": "text/event-stream; charset=utf-8",
        "Cache-Control": "no-cache, no-transform",
        "X-Accel-Buffering": "no",
    })


@app.callback(
    Output("event-source-get", "operation"),
    Input("event-source-get-open", "n_clicks"),
    Input("event-source-get-close", "n_clicks"),
    prevent_initial_call=True,
)
def control_get_stream(_, __):
    return "close" if ctx.triggered_id == "event-source-get-close" else "open"


@app.callback(
    Output("event-source-get-output", "code"),
    Input("event-source-get", "status"),
    Input("event-source-get", "streamData"),
)
def show_get_stream(status, data):
    return json.dumps({"status": status, "data": data or ""}, ensure_ascii=False, indent=2)
"""


POST_CALLBACK = """@app.server.post("/api/examples/event-source-post")
def event_source_post():
    payload = request.get_json(silent=True) or {}
    message = payload.get("message", "POST SSE")
    def generate():
        for index in range(1, 4):
            yield f"event: update\\ndata: {message} {index}\\n\\n"
            time.sleep(0.15)
    return Response(generate(), headers={
        "Content-Type": "text/event-stream; charset=utf-8",
        "Cache-Control": "no-cache, no-transform",
        "X-Accel-Buffering": "no",
    })


@app.callback(
    Output("event-source-post", "operation"),
    Output("event-source-post", "body"),
    Input("event-source-post-open", "n_clicks"),
    Input("event-source-post-close", "n_clicks"),
    State("event-source-post-input", "value"),
    prevent_initial_call=True,
)
def control_post_stream(_, __, message):
    operation = "close" if ctx.triggered_id == "event-source-post-close" else "open"
    return operation, {"message": message or "POST SSE"}


@app.callback(
    Output("event-source-post-output", "code"),
    Input("event-source-post", "status"),
    Input("event-source-post", "streamData"),
)
def show_post_stream(status, data):
    return json.dumps({"status": status, "data": data or ""}, ensure_ascii=False, indent=2)
"""


DEMOS = (
    DemoSpec(
        "event-source-get",
        "event-source",
        "GET 请求",
        "使用浏览器原生 EventSource 接收 GET SSE 流。",
        get_stream,
        python_callback=GET_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "event-source-post",
        "event-source",
        "POST 请求",
        "使用 fetch 流发送请求头和 JSON 请求体，并解析 SSE 消息。",
        post_stream,
        python_callback=POST_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    for prefix in ("event-source-get", "event-source-post"):
        outputs = [Output(prefix, "operation")]
        states = []
        if prefix.endswith("post"):
            outputs.append(Output(prefix, "body"))
            states.append(State("event-source-post-input", "value"))
        inputs: dict[str, Input | State] = {
            "open_clicks": Input(f"{prefix}-open", "n_clicks"),
            "close_clicks": Input(f"{prefix}-close", "n_clicks"),
        }
        if prefix.endswith("post"):
            inputs["message"] = states[0]

        @app.callback(
            *outputs,
            prevent_initial_call=True,
            inputs=inputs,
        )
        def control_stream(open_clicks, close_clicks, message=None, _prefix=prefix):
            operation = "close" if ctx.triggered_id == f"{_prefix}-close" else "open"
            if _prefix.endswith("post"):
                return operation, {"message": message or "POST SSE"}
            return operation

        app.callback(
            Output(f"{prefix}-output", "code"),
            inputs={"status": Input(prefix, "status"), "data": Input(prefix, "streamData")},
        )(
            lambda status, data: json.dumps(
                {"status": status, "data": data or ""},
                ensure_ascii=False,
                indent=2,
            )
        )
