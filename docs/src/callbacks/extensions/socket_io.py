"""Callbacks for the SocketIO documentation page."""

from __future__ import annotations

from dash import Input, Output, Patch, State, ctx, html, no_update, set_props

from ...extensions.init_api_client import get_api_client
from ...utils.i18n import normalize_locale
from .event_source import simulate_openai_stream

STREAM_OUTPUT_CLIENTSIDE_CALLBACK = """function (message) {
    if (!message) return dash_clientside.no_update;
    const data = message.data || {};
    if (message.event === "stream_chunk") {
        if (data.index === 1) {
            dash_clientside.set_props('socket-io-stream-stop', {disabled: false});
        }
        if (data.index === 1) return String(data.text || "");
        return new dash_clientside.Patch().add([], String(data.text || "")).build();
    }
    return dash_clientside.no_update;
}"""

STREAM_STOP_CLIENTSIDE_CALLBACK = """function (clicks) {
    if (!clicks) return dash_clientside.no_update;
    dash_clientside.set_props('socket-io-stream-stop', {loading: true});
    return {event: 'stream_cancel', data: {click: clicks}};
}"""

PROGRESS_OUTPUT_CLIENTSIDE_CALLBACK = """function (message) {
    if (!message) return [dash_clientside.no_update, dash_clientside.no_update];
    const data = message.data || {};
    if (message.event === "job_progress") {
        const english = document.documentElement.lang === "en-us";
        const labels = english
            ? {queued: "Queued", preparing: "Preparing data", processing: "Processing records",
               calculating: "Calculating results", writing: "Writing output", completed: "Completed"}
            : {queued: "任务已排队", preparing: "正在准备数据", processing: "正在处理记录",
               calculating: "正在计算结果", writing: "正在写入结果", completed: "任务已完成"};
        return [data.percent ?? 0, labels[data.stage] || dash_clientside.no_update];
    }
    if (message.event === "job_status") {
        const english = document.documentElement.lang === "en-us";
        const status = data.status === "running"
            ? (english ? "Running" : "运行中")
            : (english ? "Completed" : "已完成");
        return [dash_clientside.no_update, status];
    }
    return [dash_clientside.no_update, dash_clientside.no_update];
}"""

AVATAR_CLIENTSIDE_CALLBACK = """function (user) {
    const value = user || "Alice";
    const colors = {Alice: "#1677ff", Bob: "#722ed1", Carol: "#13a8a8"};
    return [value.slice(0, 1).toUpperCase(), {backgroundColor: colors[value] || "#1677ff", color: "#fff"}];
}"""

FILE_CLIENTSIDE_CALLBACK = """function (message, buffer) {
    if (!message) return [dash_clientside.no_update, dash_clientside.no_update];
    const data = message.data || {};
    if (message.event === "file_chunk") {
        const content = data.content || "";
        const update = buffer && buffer.transferId === data.transferId
            ? new dash_clientside.Patch().assign(['chunks', String(data.index)], content).build()
            : {transferId: data.transferId, chunks: {[String(data.index)]: content}};
        return [update, dash_clientside.no_update];
    }
    if (message.event === "file_complete") {
        const chunks = (buffer && buffer.chunks) || {};
        const content = Object.keys(chunks).sort((a, b) => Number(a) - Number(b)).map((key) => chunks[key]).join("");
        return [{}, {content, filename: data.filename || "socketio-data.csv", type: "text/csv"}];
    }
    return [dash_clientside.no_update, dash_clientside.no_update];
}"""


def register_callbacks(app):  # noqa: C901 - one registration entry keeps this page's callbacks colocated
    @app.callback(
        Output("socket-io-native-output", "children"),
        Input("socket-io-native-start", "n_clicks"),
        State("socket-io-native-input", "value"),
        State("socket-io-native-stop", "n_clicks"),
        State("locale", "data"),
        websocket=True,
        running=[
            (Output("socket-io-native-start", "loading"), True, False),
            (Output("socket-io-native-start", "disabled"), True, False),
            (Output("socket-io-native-stop", "disabled"), False, True),
        ],
        prevent_initial_call=True,
    )
    async def stream_with_dash_websocket(_, prompt, stop_clicks, locale):
        websocket = ctx.websocket
        set_props("socket-io-native-output", {"children": ""})
        async for token in simulate_openai_stream(prompt or "", locale):
            if websocket and (
                websocket.is_shutdown
                or (await websocket.get_prop("socket-io-native-stop", "n_clicks") or 0) != (stop_clicks or 0)
            ):
                break
            patch = Patch()
            patch += token
            set_props("socket-io-native-output", {"children": patch})
        return no_update

    @app.callback(
        Input("socket-io-stream-start", "n_clicks"),
        State("socket-io-stream", "socketId"),
        State("preferences", "data"),
        running=[
            (Output("socket-io-stream-start", "loading"), True, False),
            (Output("socket-io-stream-start", "disabled"), True, False),
            (Output("socket-io-stream-stop", "disabled"), True, True),
            (Output("socket-io-stream-stop", "loading"), False, False),
        ],
        prevent_initial_call=True,
    )
    async def start_streaming(_, socket_id, preferences):
        if not socket_id:
            return
        await get_api_client(app).run_socket_task("stream", socket_id, normalize_locale(preferences))

    app.clientside_callback(
        STREAM_STOP_CLIENTSIDE_CALLBACK,
        Output("socket-io-stream", "emit"),
        Input("socket-io-stream-stop", "n_clicks"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        STREAM_OUTPUT_CLIENTSIDE_CALLBACK,
        Output("socket-io-stream-output", "children"),
        Input("socket-io-stream", "message"),
        prevent_initial_call=True,
    )

    @app.callback(
        Input("socket-io-progress-start", "n_clicks"),
        State("socket-io-progress", "socketId"),
        running=[(Output("socket-io-progress-start", "loading"), True, False)],
        prevent_initial_call=True,
    )
    async def start_progress_task(n_clicks, socket_id):
        if not socket_id:
            return
        await get_api_client(app).run_socket_task("progress", socket_id)

    app.clientside_callback(
        PROGRESS_OUTPUT_CLIENTSIDE_CALLBACK,
        Output("socket-io-progress-bar", "percent"),
        Output("socket-io-progress-status", "children"),
        Input("socket-io-progress", "message"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        AVATAR_CLIENTSIDE_CALLBACK,
        Output("socket-io-chat-avatar", "children"),
        Output("socket-io-chat-avatar", "style"),
        Input("socket-io-chat-user", "value"),
    )

    @app.callback(
        Output("socket-io-chat", "emit"),
        Input("socket-io-chat-send", "n_clicks"),
        State("socket-io-chat-user", "value"),
        State("socket-io-chat-text", "value"),
        prevent_initial_call=True,
    )
    def send_chat_message(n_clicks, sender, text):
        return {
            "event": "chat_send",
            "data": {"sender": sender, "text": text},
            "acknowledgement": True,
        }

    @app.callback(
        Output("socket-io-chat-output", "children"),
        Input("socket-io-chat", "message"),
        State("socket-io-chat-output", "children"),
        prevent_initial_call=True,
    )
    def append_chat_message(message, children):
        if not message or message.get("event") != "chat_message":
            return no_update
        data = message.get("data") or {}
        items = Patch()
        for _ in range(max(0, len(children or []) - 19)):
            del items[0]
        items.append(html.Div([html.Strong(f"{data.get('sender', 'Anonymous')}: "), str(data.get("text") or "")]))
        return items

    @app.callback(
        Input("socket-io-file-start", "n_clicks"),
        State("socket-io-file", "socketId"),
        running=[(Output("socket-io-file-start", "loading"), True, False)],
        prevent_initial_call=True,
    )
    async def start_file_transfer(n_clicks, socket_id):
        if not socket_id:
            return
        await get_api_client(app).run_socket_task("file", socket_id)

    app.clientside_callback(
        FILE_CLIENTSIDE_CALLBACK,
        Output("socket-io-file-buffer", "data"),
        Output("socket-io-file-download", "data"),
        Input("socket-io-file", "message"),
        State("socket-io-file-buffer", "data"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        AVATAR_CLIENTSIDE_CALLBACK,
        Output("socket-io-room-avatar", "children"),
        Output("socket-io-room-avatar", "style"),
        Input("socket-io-room-user", "value"),
    )

    @app.callback(
        Output("socket-io-room", "emit"),
        Input("socket-io-room-join", "n_clicks"),
        State("socket-io-room-name", "value"),
        running=[(Output("socket-io-room-join", "loading"), True, False)],
        prevent_initial_call=True,
    )
    def join_selected_room(n_clicks, room):
        return {
            "event": "room_join",
            "data": {"room": room},
            "acknowledgement": True,
        }

    @app.callback(
        Output("socket-io-room", "emit", allow_duplicate=True),
        Input("socket-io-room-leave", "n_clicks"),
        State("socket-io-room-name", "value"),
        running=[(Output("socket-io-room-leave", "loading"), True, False)],
        prevent_initial_call=True,
    )
    def leave_selected_room(n_clicks, room):
        return {
            "event": "room_leave",
            "data": {"room": room},
            "acknowledgement": True,
        }

    @app.callback(
        Output("socket-io-room", "emit", allow_duplicate=True),
        Input("socket-io-room-send", "n_clicks"),
        State("socket-io-room-name", "value"),
        State("socket-io-room-user", "value"),
        State("socket-io-room-text", "value"),
        prevent_initial_call=True,
    )
    def send_room_message(n_clicks, room, sender, text):
        return {
            "event": "room_send",
            "data": {"room": room, "sender": sender, "text": text},
            "acknowledgement": True,
        }

    @app.callback(
        Output("socket-io-room-output", "children"),
        Input("socket-io-room", "message"),
        State("socket-io-room-output", "children"),
        State("socket-io-room-name", "options"),
        State("preferences", "data"),
        prevent_initial_call=True,
    )
    def append_room_message(message, children, room_options, preferences):
        if not message:
            return no_update
        data = message.get("data") or {}
        items = Patch()
        for _ in range(max(0, len(children or []) - 19)):
            del items[0]
        room = data.get("room")
        room_label = next(
            (option.get("label") for option in room_options or [] if option.get("value") == room),
            room,
        )
        english = normalize_locale(preferences) == "en-us"
        if message.get("event") == "room_message":
            text = f"[{room_label}] {data.get('sender')}: {data.get('text')}"
        elif message.get("event") == "room_event":
            action = data.get("action")
            action_label = ("Joined" if english else "已加入") if action == "joined" else ("Left" if english else "已离开")
            text = f"{action_label}：{room_label}"
        else:
            return no_update
        items.append(html.Div(text))
        return items

    @app.callback(
        Output("socket-io-room-join", "disabled"),
        Output("socket-io-room-leave", "disabled"),
        Output("socket-io-room-name", "disabled"),
        Output("socket-io-room-send", "disabled"),
        Output("socket-io-room-status", "children"),
        Input("socket-io-room", "message"),
        State("socket-io-room-name", "options"),
        State("preferences", "data"),
        prevent_initial_call=True,
    )
    def update_room_controls(message, room_options, preferences):
        if not message or message.get("event") != "room_event":
            return no_update, no_update, no_update, no_update, no_update
        data = message.get("data") or {}
        joined = data.get("action") == "joined"
        room = data.get("room")
        room_label = next(
            (option.get("label") for option in room_options or [] if option.get("value") == room),
            room,
        )
        english = normalize_locale(preferences) == "en-us"
        if joined:
            status = f"Joined room: {room_label}" if english else f"已加入房间：{room_label}"
        else:
            status = f"Left room: {room_label}" if english else f"已离开房间：{room_label}"
        return joined, not joined, joined, not joined, status
