from __future__ import annotations

from dash import dcc, html

import dash_antd_components as dac

from ...spec import DemoSpec

USER_OPTIONS = [
    {"label": "Alice", "value": "Alice"},
    {"label": "Bob", "value": "Bob"},
    {"label": "Carol", "value": "Carol"},
]
ROOM_OPTIONS = [
    {"label": "项目甲组", "value": "project-alpha"},
    {"label": "项目乙组", "value": "project-beta"},
    {"label": "项目丙组", "value": "project-gamma"},
]


def user_select(component_id: str, avatar_id: str, value: str = "Alice"):
    return dac.Select(
        id=component_id,
        value=value,
        options=USER_OPTIONS,
        prefix=dac.Avatar(
            value[0],
            id=avatar_id,
            size="small",
            style={"backgroundColor": "#1677ff", "color": "#fff"},
        ),
        style={"width": 180},
    )


def output_panel(component_id: str, initial: str):
    return dac.Collapse(
        items=[
            {
                "key": "callback-output",
                "label": "回调输出",
                "forceRender": True,
                "children": dac.Prism(initial, id=component_id, language="json", theme="system"),
            }
        ],
        bordered=False,
        expandIconPlacement="end",
    )


def basic():
    return dac.Flex(
        [
            dac.SocketIO(
                id="socket-io-basic",
                events=["welcome", "echo"],
                options={"transports": ["websocket"]},
            ),
            dac.Flex(
                [
                    dac.Input(id="socket-io-basic-input", value="Hello from Dash", style={"width": 280}),
                    dac.Button("发送", id="socket-io-basic-send", type="primary"),
                    dac.Button("连接", id="socket-io-basic-connect"),
                    dac.Button("断开", id="socket-io-basic-disconnect"),
                ],
                gap="small",
                wrap=True,
            ),
            output_panel("socket-io-basic-output", '{"status": "DISCONNECTED", "socketId": null}'),
        ],
        vertical=True,
        gap="medium",
    )


def streaming():
    return dac.Flex(
        [
            dac.SocketIO(
                id="socket-io-stream",
                events=["stream_chunk", "stream_complete"],
                options={"transports": ["websocket"]},
            ),
            dac.Button("开始流式输出", id="socket-io-stream-start", type="primary"),
            dac.Paragraph(
                "生成内容将在这里逐步显示。",
                id="socket-io-stream-output",
                style={"minHeight": 150, "whiteSpace": "pre-wrap", "lineHeight": 1.8, "marginBottom": 0},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def progress():
    return dac.Flex(
        [
            dac.SocketIO(
                id="socket-io-progress",
                events=["job_progress", "job_status"],
                options={"transports": ["websocket"]},
            ),
            dac.Button("启动任务", id="socket-io-progress-start", type="primary"),
            dac.Progress(id="socket-io-progress-bar", percent=0),
            dac.Text("等待任务", id="socket-io-progress-status", type="secondary"),
        ],
        vertical=True,
        gap="small",
    )


def chat():
    return dac.Flex(
        [
            dac.SocketIO(
                id="socket-io-chat",
                events=["chat_message"],
                options={"transports": ["websocket"]},
            ),
            dac.Flex(
                [
                    user_select("socket-io-chat-user", "socket-io-chat-avatar"),
                    dac.Input(id="socket-io-chat-text", value="大家好", placeholder="消息", style={"width": 280}),
                    dac.Button("广播消息", id="socket-io-chat-send", type="primary"),
                ],
                gap="small",
                wrap=True,
            ),
            html.Div(
                id="socket-io-chat-output",
                className="space-y-2",
                style={"minHeight": 72, "maxHeight": 220, "overflowY": "auto"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def file_stream():
    return dac.Flex(
        [
            dac.SocketIO(
                id="socket-io-file",
                events=["file_chunk", "file_complete"],
                options={"transports": ["websocket"]},
            ),
            dcc.Store(id="socket-io-file-buffer", data={}),
            dcc.Download(id="socket-io-file-download"),
            dac.Button("流式生成并下载 CSV", id="socket-io-file-start", type="primary"),
        ],
        vertical=True,
        gap="small",
    )


def rooms():
    return dac.Flex(
        [
            dac.SocketIO(
                id="socket-io-room",
                events=["room_event", "room_message"],
                options={"transports": ["websocket"]},
            ),
            dac.Flex(
                [
                    dac.Select(
                        id="socket-io-room-name",
                        value="project-alpha",
                        options=ROOM_OPTIONS,
                        style={"width": 180},
                    ),
                    user_select("socket-io-room-user", "socket-io-room-avatar", "Bob"),
                    dac.Button("加入房间", id="socket-io-room-join", type="primary"),
                    dac.Button("离开房间", id="socket-io-room-leave", disabled=True),
                ],
                gap="small",
                wrap=True,
            ),
            dac.Flex(
                [
                    dac.Input(id="socket-io-room-text", value="仅房间内可见的消息", placeholder="房间消息", style={"width": 300}),
                    dac.Button("发送到房间", id="socket-io-room-send", disabled=True),
                ],
                gap="small",
                wrap=True,
            ),
            dac.Text("尚未加入房间", id="socket-io-room-status", type="secondary"),
            html.Div(
                id="socket-io-room-output",
                className="space-y-2",
                style={"minHeight": 72, "maxHeight": 220, "overflowY": "auto"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


BASIC_SERVER_SOURCE = """from socketio import AsyncServer

socketio: AsyncServer = app.server.state.socketio


@socketio.on("connect")
async def handle_connect(sid, environ, auth=None):
    await socketio.emit(
        "welcome",
        {"message": "Socket.IO connected", "authenticated": bool(auth)},
        to=sid,
    )


@socketio.on("echo")
async def handle_echo(sid, data):
    await socketio.emit("echo", {"socketId": sid, **data}, to=sid)
    return {"accepted": True, "receivedEvent": "echo"}
"""

BASIC_CALLBACK = """@app.callback(
    Output("socket-io-basic", "emit"),
    Input("socket-io-basic-send", "n_clicks"),
    State("socket-io-basic-input", "value"),
    prevent_initial_call=True,
)
def send_socket_message(n_clicks, message):
    return {"event": "echo", "data": {"message": message}, "acknowledgement": True, "timeout": 5000}


@app.callback(
    Output("socket-io-basic-output", "code"),
    Input("socket-io-basic", "status"),
    Input("socket-io-basic", "socketId"),
    Input("socket-io-basic", "message"),
    Input("socket-io-basic", "acknowledgement"),
    Input("socket-io-basic", "error"),
)
def show_socket_state(status, socket_id, message, acknowledgement, error):
    return json.dumps(
        {
            "status": status,
            "socketId": socket_id,
            "message": message,
            "acknowledgement": acknowledgement,
            "error": error,
        },
        ensure_ascii=False,
        indent=2,
    )
"""

STREAM_SERVER_SOURCE = """async def stream_text(sid, locale):
    for index, word in enumerate(generate_response(locale), start=1):
        await socketio.emit("stream_chunk", {"text": word, "index": index}, to=sid)
        await socketio.sleep(0.08)
    await socketio.emit("stream_complete", {}, to=sid)
"""

STREAM_CALLBACK = """@app.callback(
    Input("socket-io-stream-start", "n_clicks"),
    State("socket-io-stream", "socketId"),
    State("usage-preferences", "data"),
    running=[(Output("socket-io-stream-start", "loading"), True, False)],
    prevent_initial_call=True,
)
async def start_streaming(n_clicks, socket_id, preferences):
    if not socket_id:
        return
    await stream_text(socket_id, normalize_locale(preferences))


app.clientside_callback(
    \"\"\"function (message, current) {
        if (!message) return dash_clientside.no_update;
        const data = message.data || {};
        if (message.event === "stream_chunk") {
            return data.index === 1 ? String(data.text || "") : `${current || ""}${data.text || ""}`;
        }
        return dash_clientside.no_update;
    }\"\"\",
    Output("socket-io-stream-output", "children"),
    Input("socket-io-stream", "message"),
    State("socket-io-stream-output", "children"),
    prevent_initial_call=True,
)
"""

PROGRESS_SERVER_SOURCE = """async def run_progress(sid):
    stages = (
        (0, "queued"),
        (20, "preparing"),
        (40, "processing"),
        (60, "calculating"),
        (80, "writing"),
        (100, "completed"),
    )
    await socketio.emit("job_status", {"status": "running"}, to=sid)
    for percent, stage in stages:
        await socketio.emit("job_progress", {"percent": percent, "stage": stage}, to=sid)
        await socketio.sleep(0.3)
    await socketio.emit("job_status", {"status": "completed"}, to=sid)
"""

PROGRESS_CALLBACK = """@app.callback(
    Input("socket-io-progress-start", "n_clicks"),
    State("socket-io-progress", "socketId"),
    running=[(Output("socket-io-progress-start", "loading"), True, False)],
    prevent_initial_call=True,
)
async def start_progress_task(n_clicks, socket_id):
    if not socket_id:
        return
    await run_progress(socket_id)


app.clientside_callback(
    \"\"\"function (message) {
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
    }\"\"\",
    Output("socket-io-progress-bar", "percent"),
    Output("socket-io-progress-status", "children"),
    Input("socket-io-progress", "message"),
    prevent_initial_call=True,
)
"""

CHAT_SERVER_SOURCE = """@socketio.on("chat_send")
async def handle_chat_send(sid, data):
    await socketio.emit("chat_message", {**data, "socketId": sid})
    return {"accepted": True}
"""

CHAT_CALLBACK = """app.clientside_callback(
    \"\"\"function (user) {
        const colors = {Alice: "#1677ff", Bob: "#722ed1", Carol: "#13a8a8"};
        return [user.slice(0, 1), {backgroundColor: colors[user], color: "#fff"}];
    }\"\"\",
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
    return {"event": "chat_send", "data": {"sender": sender, "text": text}, "acknowledgement": True}


@app.callback(
    Output("socket-io-chat-output", "children"),
    Input("socket-io-chat", "message"),
    State("socket-io-chat-output", "children"),
    prevent_initial_call=True,
)
def append_chat_message(message, children):
    data = message["data"]
    return [*(children or [])[-19:], html.Div(f"{data['sender']}: {data['text']}")]
"""

FILE_SERVER_SOURCE = """import time


async def stream_file(sid):
    content = build_csv()
    chunks = split_into_small_chunks(content)
    transfer_id = f"csv-{int(time.time() * 1000)}"
    for index, chunk in enumerate(chunks):
        await socketio.emit(
            "file_chunk",
            {"transferId": transfer_id, "index": index, "total": len(chunks), "content": chunk},
            to=sid,
        )
    await socketio.emit(
        "file_complete",
        {"transferId": transfer_id, "filename": "socketio-data.csv"},
        to=sid,
    )
"""

FILE_CALLBACK = """@app.callback(
    Input("socket-io-file-start", "n_clicks"),
    State("socket-io-file", "socketId"),
    running=[(Output("socket-io-file-start", "loading"), True, False)],
    prevent_initial_call=True,
)
async def start_file_transfer(n_clicks, socket_id):
    if not socket_id:
        return
    await stream_file(socket_id)


app.clientside_callback(
    \"\"\"function (message, buffer) {
        if (!message) {
            return [dash_clientside.no_update, dash_clientside.no_update];
        }
        const data = message.data || {};
        if (message.event === "file_chunk") {
            const current = buffer && buffer.transferId === data.transferId
                ? {...buffer, chunks: {...(buffer.chunks || {})}}
                : {transferId: data.transferId, chunks: {}};
            current.chunks[String(data.index)] = data.content || "";
            return [current, dash_clientside.no_update];
        }
        const chunks = (buffer && buffer.chunks) || {};
        const content = Object.keys(chunks)
            .sort((a, b) => Number(a) - Number(b))
            .map((key) => chunks[key])
            .join("");
        return [{}, {content, filename: data.filename, type: "text/csv"}];
    }\"\"\",
    Output("socket-io-file-buffer", "data"),
    Output("socket-io-file-download", "data"),
    Input("socket-io-file", "message"),
    State("socket-io-file-buffer", "data"),
    prevent_initial_call=True,
)
"""

ROOM_SERVER_SOURCE = """# Configure AsyncRedisManager when the FastAPI app starts.
socketio = app.server.state.socketio


@socketio.on("room_join")
async def handle_room_join(sid, data):
    await socketio.enter_room(sid, data["room"])
    await socketio.emit("room_event", {"action": "joined", "room": data["room"]}, to=sid)


@socketio.on("room_send")
async def handle_room_send(sid, data):
    await socketio.emit("room_message", data, room=data["room"])


@socketio.on("room_leave")
async def handle_room_leave(sid, data):
    await socketio.leave_room(sid, data["room"])
"""

ROOM_CALLBACK = """app.clientside_callback(
    \"\"\"function (user) {
        const colors = {Alice: "#1677ff", Bob: "#722ed1", Carol: "#13a8a8"};
        return [user.slice(0, 1), {backgroundColor: colors[user], color: "#fff"}];
    }\"\"\",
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
    return {"event": "room_join", "data": {"room": room}, "acknowledgement": True}


@app.callback(
    Output("socket-io-room", "emit", allow_duplicate=True),
    Input("socket-io-room-leave", "n_clicks"),
    State("socket-io-room-name", "value"),
    running=[(Output("socket-io-room-leave", "loading"), True, False)],
    prevent_initial_call=True,
)
def leave_selected_room(n_clicks, room):
    return {"event": "room_leave", "data": {"room": room}, "acknowledgement": True}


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
    Output("socket-io-room-join", "disabled"),
    Output("socket-io-room-leave", "disabled"),
    Output("socket-io-room-name", "disabled"),
    Output("socket-io-room-send", "disabled"),
    Output("socket-io-room-status", "children"),
    Input("socket-io-room", "message"),
    prevent_initial_call=True,
)
def update_room_controls(message):
    if message["event"] != "room_event":
        return no_update, no_update, no_update, no_update, no_update
    joined = message["data"]["action"] == "joined"
    room = message["data"]["room"]
    status = f"已加入房间：{room}" if joined else f"已离开房间：{room}"
    return joined, not joined, joined, not joined, status
"""


DEMOS = (
    DemoSpec(
        "socket-io-basic",
        "socket-io",
        "双向通信",
        "使用默认命名空间发送事件，并读取连接 ID、带序号的消息和服务端确认回执。",
        basic,
        python_preamble=BASIC_SERVER_SOURCE,
        python_callback=BASIC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "socket-io-stream",
        "socket-io",
        "实时流式输出",
        "使用浏览器端回调逐块接收 LLM 响应或日志内容，避免每个分块经过 Dash JSON 回调。",
        streaming,
        python_preamble=STREAM_SERVER_SOURCE,
        python_callback=STREAM_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "socket-io-progress",
        "socket-io",
        "进度通知与状态更新",
        "将后台任务进度和状态作为独立事件实时推送。",
        progress,
        python_preamble=PROGRESS_SERVER_SOURCE,
        python_callback=PROGRESS_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "socket-io-chat",
        "socket-io",
        "实时聊天与多用户广播",
        "通过用户选择器切换头像并向所有已连接用户广播消息；打开另一个页面即可观察实时同步。",
        chat,
        python_preamble=CHAT_SERVER_SOURCE,
        python_callback=CHAT_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "socket-io-file",
        "socket-io",
        "文件流式传输",
        "通过短生命周期分块传输生成的 CSV，并在浏览器端合并后交给 dcc.Download。",
        file_stream,
        python_preamble=FILE_SERVER_SOURCE,
        python_callback=FILE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "socket-io-rooms",
        "socket-io",
        "房间隔离通信",
        "使用用户与房间选择器加入指定房间，通过 Redis 跨实例广播，并为轻量活动摘要设置五分钟有效期。",
        rooms,
        python_preamble=ROOM_SERVER_SOURCE,
        python_callback=ROOM_CALLBACK,
        source="dash",
    ),
)
