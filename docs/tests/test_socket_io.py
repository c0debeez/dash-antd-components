import asyncio
from typing import Any, cast
from unittest.mock import AsyncMock

from src.extensions.init_socketio import remember_room_activity, run_progress, stream_file, stream_text
from src.layouts.extensions.socket_io import layout as socket_io_layout

from src import create_app


def test_socket_io_component_serializes_commands_and_state():
    import dash_antd_components as dac

    component = dac.SocketIO(
        id="socket",
        events=["welcome", "echo"],
        auth={"role": "demo"},
        options={"transports": ["websocket"], "reconnectionAttempts": 3},
        emit={
            "event": "echo",
            "data": {"message": "hello"},
            "acknowledgement": True,
            "timeout": 5000,
        },
    )

    payload = component.to_plotly_json()["props"]
    assert "namespace" not in payload
    assert payload["events"] == ["welcome", "echo"]
    assert payload["options"]["transports"] == ["websocket"]


def test_socket_io_exposes_the_compact_public_api():
    import dash_antd_components as dac

    properties = set(dac.SocketIO().available_properties)
    socket_properties = {
        "url",
        "namespace",
        "events",
        "auth",
        "autoConnect",
        "options",
        "emit",
        "operation",
        "status",
        "socketId",
        "message",
        "acknowledgement",
        "error",
    }
    removed_properties = {
        "path",
        "query",
        "transports",
        "withCredentials",
        "reconnection",
        "reconnectionAttempts",
        "reconnectionDelay",
        "reconnectionDelayMax",
        "randomizationFactor",
        "timeout",
    }

    assert socket_properties <= properties
    assert removed_properties.isdisjoint(properties)


def test_docs_socket_io_registers_only_documented_default_namespace_events():
    app = create_app({"TESTING": True})
    server = app.state.socketio

    assert set(server.handlers["/"]) == {
        "stream_request",
        "stream_cancel",
        "progress_request",
        "chat_send",
        "file_request",
        "room_join",
        "room_leave",
        "room_send",
    }


def test_docs_socket_io_streams_progress_and_file_chunks(monkeypatch):
    from importlib import import_module

    app = create_app({"TESTING": True})
    server = app.state.socketio
    emitted = []

    async def emit(event, data, **kwargs):
        emitted.append((event, data, kwargs))

    async def no_sleep(delay):
        del delay

    server.emit = emit
    module = import_module("src.extensions.init_socketio")
    monkeypatch.setattr(module.asyncio, "sleep", no_sleep)
    asyncio.run(stream_text(server, "socket-1", "zh-cn"))
    asyncio.run(run_progress(server, "socket-1"))
    asyncio.run(stream_file(server, "socket-1"))

    names = [event for event, _, _ in emitted]
    assert "stream_chunk" in names
    assert "stream_complete" in names
    assert "job_progress" in names
    assert "job_status" in names
    assert "file_chunk" in names
    assert "file_complete" in names
    streamed_text = "".join(data["text"] for event, data, _ in emitted if event == "stream_chunk")
    progress_stages = [data["stage"] for event, data, _ in emitted if event == "job_progress"]
    assert "避免每个分块都经过 Dash JSON 请求" in streamed_text
    assert progress_stages == ["queued", "preparing", "processing", "calculating", "writing", "completed"]


def test_docs_socket_io_stream_can_be_cancelled():
    server = AsyncMock()

    async def run():
        cancel_event = asyncio.Event()
        cancel_event.set()
        await stream_text(server, "socket-1", "zh-cn", cancel_event)

    asyncio.run(run())

    server.emit.assert_awaited_once_with(
        "stream_complete",
        {"chunks": 0, "cancelled": True},
        to="socket-1",
    )


def test_stream_cancel_event_is_connection_scoped():
    app = create_app({"TESTING": True})
    first, second = asyncio.Event(), asyncio.Event()
    app.state.socketio_stream_cancellations = {"socket-1": first, "socket-2": second}
    cancel = app.state.socketio.handlers["/"]["stream_cancel"]
    assert asyncio.run(cancel("socket-1", {})) == {"accepted": True}
    assert first.is_set()
    assert not second.is_set()
    assert asyncio.run(cancel("missing", {})) == {"accepted": False}


def test_stream_cancellation_interrupts_the_chunk_wait(monkeypatch):
    server = AsyncMock()

    async def run():
        cancel_event = asyncio.Event()

        async def emit(event, data, **kwargs):
            if event == "stream_chunk":
                asyncio.get_running_loop().call_soon(cancel_event.set)

        server.emit.side_effect = emit
        sleep = AsyncMock(side_effect=AssertionError("Cancellation must not wait for a fixed sleep"))
        monkeypatch.setattr("src.extensions.init_socketio.asyncio.sleep", sleep)
        await stream_text(server, "socket-1", "zh-cn", cancel_event)
        sleep.assert_not_awaited()

    asyncio.run(run())
    assert server.emit.await_args_list[-1].args == ("stream_complete", {"chunks": 1, "cancelled": True})


def test_stream_cancel_preserves_configured_remote_backend():
    app = create_app({"TESTING": True, "BACKEND_API_URL": "https://backend.example/"})
    app.state.api_client = AsyncMock()
    cancel = app.state.socketio.handlers["/"]["stream_cancel"]
    assert asyncio.run(cancel("remote-socket", {})) == {"accepted": True}
    app.state.api_client.cancel_socket_task.assert_awaited_once_with("stream", "remote-socket")


def test_docs_socket_io_broadcasts_chat_and_isolates_rooms():
    app = create_app({"TESTING": True})
    server = app.state.socketio
    emitted = []

    async def emit(event, data, **kwargs):
        emitted.append((event, data, kwargs))

    server.emit = emit
    server.enter_room = AsyncMock()
    chat_ack = asyncio.run(server.handlers["/"]["chat_send"]("socket-1", {"sender": "A", "text": "hello"}))
    join_ack = asyncio.run(server.handlers["/"]["room_join"]("socket-1", {"room": "alpha"}))
    room_ack = asyncio.run(server.handlers["/"]["room_send"]("socket-1", {"room": "alpha", "sender": "A", "text": "private"}))

    assert chat_ack == {"accepted": True}
    assert join_ack == {"accepted": True, "room": "alpha"}
    assert room_ack == {"accepted": True, "room": "alpha"}
    server.enter_room.assert_awaited_once_with("socket-1", "alpha")
    assert ("chat_message", {"sender": "A", "text": "hello", "socketId": "socket-1"}, {}) in emitted
    assert ("room_message", {"room": "alpha", "sender": "A", "text": "private"}, {"to": "alpha"}) in emitted


def test_docs_socket_io_uses_running_for_streaming_and_select_controls():
    import dash_antd_components as dac

    app = create_app({"TESTING": True})
    callback_specs = {item["output"]: item for item in app.state.dash._callback_list}

    for output in (
        "socket-io-stream-output.children",
        "..socket-io-progress-bar.percent...socket-io-progress-status.children..",
        "..socket-io-file-buffer.data...socket-io-file-download.data..",
    ):
        assert callback_specs[output]["clientside_function"] is not None

    stream_callback = next(
        item
        for item in callback_specs.values()
        if item.get("running", {}).get("running", {}).get("socket-io-stream-start.loading") is True
    )
    assert stream_callback["clientside_function"] is None
    assert stream_callback["inputs"] == [
        {"id": "socket-io-stream-start", "property": "n_clicks"},
    ]
    assert {state["id"] for state in stream_callback["state"]} == {"socket-io-stream", "preferences"}
    assert stream_callback["running"]["running"] == {
        "socket-io-stream-start.loading": True,
        "socket-io-stream-start.disabled": True,
        "socket-io-stream-stop.disabled": True,
        "socket-io-stream-stop.loading": False,
    }
    assert stream_callback["running"]["runningOff"] == {
        "socket-io-stream-start.loading": False,
        "socket-io-stream-start.disabled": False,
        "socket-io-stream-stop.disabled": True,
        "socket-io-stream-stop.loading": False,
    }
    stop_callback = next(
        item for item in callback_specs.values() if item["inputs"] == [{"id": "socket-io-stream-stop", "property": "n_clicks"}]
    )
    assert not stop_callback.get("running")
    assert stop_callback["clientside_function"] is not None
    assert stop_callback["output"] == "socket-io-stream.emit"
    assert stop_callback["state"] == []

    progress_callback = next(
        item
        for item in callback_specs.values()
        if item.get("running", {}).get("running") == {"socket-io-progress-start.loading": True}
    )
    assert progress_callback["clientside_function"] is None
    assert progress_callback["running"]["running"] == {"socket-io-progress-start.loading": True}
    assert progress_callback["running"]["runningOff"] == {"socket-io-progress-start.loading": False}

    file_callback = next(
        item
        for item in callback_specs.values()
        if item.get("running", {}).get("running") == {"socket-io-file-start.loading": True}
    )
    assert file_callback["clientside_function"] is None
    assert file_callback["inputs"] == [{"id": "socket-io-file-start", "property": "n_clicks"}]
    assert file_callback["running"]["runningOff"] == {"socket-io-file-start.loading": False}

    stream_source = socket_io_layout.DEMOS[0].python_source
    assert '(Output("socket-io-stream-start", "loading"), True, False)' in stream_source
    assert '(Output("socket-io-stream-stop", "disabled"), True, True)' in stream_source
    assert 'Output("socket-io-stream", "emit")' in stream_source
    assert "stream_cancel" in stream_source
    file_source = socket_io_layout.DEMOS[3].python_source
    assert 'running=[(Output("socket-io-file-start", "loading"), True, False)]' in file_source
    assert 'Output("socket-io-file", "emit")' not in file_source

    chat_controls = cast(Any, socket_io_layout.chat()).children[1].children
    chat_user = chat_controls[0]
    room_controls = cast(Any, socket_io_layout.rooms()).children[1].children
    room_select, room_user, join_button, leave_button = room_controls

    assert isinstance(chat_user, dac.Select)
    assert isinstance(cast(Any, chat_user).prefix, dac.Avatar)
    assert isinstance(room_select, dac.Select)
    assert cast(Any, room_select).options == socket_io_layout.ROOM_OPTIONS
    assert [option["label"] for option in cast(Any, room_select).options] == ["项目甲组", "项目乙组", "项目丙组"]
    assert isinstance(cast(Any, room_user).prefix, dac.Avatar)
    assert "disabled" not in join_button.to_plotly_json()["props"]
    assert leave_button.disabled is True

    stream_controls = cast(Any, socket_io_layout.streaming()).children[1].children
    start_button, stop_button = stream_controls
    assert start_button.icon.icon == "play-circle-filled"
    assert stop_button.icon.icon == "stop-filled"
    assert stop_button.danger is True
    assert stop_button.disabled is True

    join_callback = callback_specs["socket-io-room.emit"]
    leave_callback = next(
        item
        for key, item in callback_specs.items()
        if key.startswith("socket-io-room.emit@")
        and item.get("running", {}).get("running") == {"socket-io-room-leave.loading": True}
    )
    assert join_callback["running"]["running"] == {"socket-io-room-join.loading": True}
    assert leave_callback["running"]["runningOff"] == {"socket-io-room-leave.loading": False}


def test_docs_socket_io_room_activity_uses_a_short_redis_ttl():
    class RedisRecorder:
        call = None

        async def set(self, key, value, *, ex):
            self.call = (key, value, ex)

    app = create_app({"TESTING": True, "SOCKETIO_ROOM_TTL_SECONDS": 300})
    recorder = RedisRecorder()
    app.state.redis = recorder
    asyncio.run(remember_room_activity(app, "project-alpha", "message"))

    assert recorder.call is not None
    assert recorder.call[0] == "dac:docs:socketio:room:project-alpha"
    assert recorder.call[2] == 300


def test_socket_io_uses_a_registered_lazy_chunk():
    import dash_antd_components as dac

    resources = cast(Any, dac.SocketIO)._js_dist
    socket_resource = next(resource for resource in resources if resource.get("relative_package_path") == "async-socket-io.js")
    assert socket_resource["async"] == "lazy"
