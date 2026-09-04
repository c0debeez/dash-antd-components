"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

import dash_antd_components as dac


def register_callbacks(app):
    for prefix in ("event-source-get", "event-source-post"):
        outputs = [Output(prefix, "operation")]
        states = [State(prefix, "status")]
        if prefix.endswith("post"):
            outputs.append(Output(prefix, "body"))
            states.append(State("event-source-post-input", "value"))
        inputs: dict[str, Input | State] = {
            "control_clicks": Input(f"{prefix}-control", "n_clicks"),
            "status": states[0],
        }
        if prefix.endswith("post"):
            inputs["message"] = states[1]

        @app.callback(
            *outputs,
            prevent_initial_call=True,
            inputs=inputs,
        )
        def control_stream(control_clicks, status, message=None, _prefix=prefix):
            operation = "close" if status in ("CONNECTING", "CONNECTED") else "open"
            if _prefix.endswith("post"):
                return operation, {"message": message or "POST SSE"}
            return operation

        @app.callback(
            Output(f"{prefix}-control", "children"),
            Output(f"{prefix}-control", "icon"),
            Input(prefix, "status"),
            State("usage-preferences", "data"),
        )
        def update_stream_control(status, preferences):
            active = status in ("CONNECTING", "CONNECTED")
            english = (preferences or {}).get("locale") == "en-us"
            return (
                ("Stop generating" if active else "Start generating") if english else ("停止生成" if active else "开始生成"),
                dac.Icon(icon="stop-outlined" if active else "play-circle-outlined"),
            )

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
