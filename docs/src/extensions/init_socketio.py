"""Async Socket.IO integration for the documentation application."""

from __future__ import annotations

import asyncio
import json
import re
import time
from typing import Any

import socketio
from fastapi import FastAPI
from loguru import logger
from redis.exceptions import RedisError

from ..config import Settings
from .websocket_logging import WebSocketLoggingMiddleware

ROOM_PATTERN = re.compile(r"[^a-zA-Z0-9:_-]")
MAX_TEXT_LENGTH = 500
MAX_ROOM_LENGTH = 64


def clean_text(value: Any, fallback: str = "") -> str:
    return str(value or fallback).strip()[:MAX_TEXT_LENGTH]


def clean_room(value: Any) -> str:
    return ROOM_PATTERN.sub("-", clean_text(value, "general"))[:MAX_ROOM_LENGTH] or "general"


async def remember_room_activity(app: FastAPI, room: str, action: str) -> None:
    """Store only short-lived room activity metadata."""
    client = app.state.redis
    if client is None:
        return
    settings: Settings = app.state.settings
    value = json.dumps({"action": action, "updatedAt": int(time.time())}, separators=(",", ":"))
    try:
        await client.set(
            f"dac:docs:socketio:room:{room}",
            value,
            ex=settings.socketio_room_ttl_seconds,
        )
    except RedisError:
        logger.opt(exception=True).warning("Unable to update the Socket.IO room activity key")


async def stream_text(
    server: socketio.AsyncServer,
    sid: str,
    locale: str,
    cancel_event: asyncio.Event | None = None,
) -> None:
    """Stream localized text to one connected client."""
    if locale == "en-us":
        text = (
            "Socket.IO streaming generation example\n\n"
            "1. The Dash callback validates the connection ID and locale before starting the server task.\n"
            "2. The server emits stream_chunk events as content becomes available. A clientside callback appends "
            "them directly, avoiding a Dash JSON request for every chunk.\n"
            "3. A stream_complete event carries completion metadata so the UI can distinguish completion, "
            "cancellation, and disconnection.\n\n"
            "Unlike one-way SSE, Socket.IO is a better fit when acknowledgements, room broadcasts, or bidirectional "
            "control are required. In production, add sequence numbers and handle retries idempotently."
        )
    else:
        text = (
            "Socket.IO 流式生成示例\n\n"
            "1. Dash 回调校验当前连接 ID 和语言偏好，再启动服务端生成任务。\n"
            "2. 服务端通过 stream_chunk 事件逐块推送内容，浏览器端回调直接拼接结果，"
            "避免每个分块都经过 Dash JSON 请求。\n"
            "3. stream_complete 事件携带完成元数据，界面可以区分正常结束、主动停止与连接中断。\n\n"
            "与单向 SSE 相比，Socket.IO 更适合需要确认、房间广播或双向控制的实时场景。"
            "生产环境应为分块添加递增序号，保证重连和重复投递时的处理幂等。"
        )
    chunks = [text[index : index + 12] for index in range(0, len(text), 12)]
    for index, chunk in enumerate(chunks, start=1):
        if cancel_event and cancel_event.is_set():
            await server.emit("stream_complete", {"chunks": index - 1, "cancelled": True}, to=sid)
            return
        await server.emit("stream_chunk", {"text": chunk, "index": index}, to=sid)
        if cancel_event is None:
            await asyncio.sleep(0.08)
        else:
            try:
                await asyncio.wait_for(cancel_event.wait(), timeout=0.08)
            except TimeoutError:
                pass
    await server.emit(
        "stream_complete", {"chunks": len(chunks), "cancelled": bool(cancel_event and cancel_event.is_set())}, to=sid
    )


async def run_progress(server: socketio.AsyncServer, sid: str) -> None:
    """Emit progress and status updates to one connected client."""
    stages = (
        (0, "queued"),
        (20, "preparing"),
        (40, "processing"),
        (60, "calculating"),
        (80, "writing"),
        (100, "completed"),
    )
    await server.emit("job_status", {"status": "running"}, to=sid)
    for value, stage in stages:
        await server.emit("job_progress", {"percent": value, "stage": stage}, to=sid)
        await asyncio.sleep(0.3)
    await server.emit("job_status", {"status": "completed"}, to=sid)


async def stream_file(server: socketio.AsyncServer, sid: str) -> None:
    """Stream a generated CSV file to one connected client."""
    content = "name,value\n" + "\n".join(f"Item {index},{index * 10}" for index in range(1, 21)) + "\n"
    chunk_size = 48
    chunks = [content[index : index + chunk_size] for index in range(0, len(content), chunk_size)]
    transfer_id = f"csv-{int(time.time() * 1000)}"
    for index, chunk in enumerate(chunks):
        await server.emit(
            "file_chunk",
            {"transferId": transfer_id, "index": index, "total": len(chunks), "content": chunk},
            to=sid,
        )
        await asyncio.sleep(0.05)
    await server.emit(
        "file_complete",
        {"transferId": transfer_id, "filename": "socketio-data.csv"},
        to=sid,
    )


def register_handlers(server: socketio.AsyncServer, app: FastAPI) -> None:  # noqa: C901
    """Register the default-namespace documentation events."""

    async def handle_stream_request(sid: str, data: Any = None):
        payload = data if isinstance(data, dict) else {}
        server.start_background_task(stream_text, server, sid, clean_text(payload.get("locale"), "zh-cn"))
        return {"accepted": True}

    async def handle_stream_cancel(sid: str, data: Any = None):
        del data
        cancel_event = getattr(app.state, "socketio_stream_cancellations", {}).get(sid)
        if cancel_event is not None:
            cancel_event.set()
            return {"accepted": True}
        if app.state.settings.backend_api_url:
            await app.state.api_client.cancel_socket_task("stream", sid)
            return {"accepted": True}
        return {"accepted": False}

    async def handle_progress_request(sid: str, data: Any = None):
        del data
        server.start_background_task(run_progress, server, sid)
        return {"accepted": True}

    async def handle_chat_send(sid: str, data: Any):
        payload = data if isinstance(data, dict) else {}
        message = {
            "sender": clean_text(payload.get("sender"), "Anonymous")[:40],
            "text": clean_text(payload.get("text")),
            "socketId": sid,
        }
        await server.emit("chat_message", message)
        return {"accepted": bool(message["text"])}

    async def handle_file_request(sid: str, data: Any = None):
        del data
        server.start_background_task(stream_file, server, sid)
        return {"accepted": True}

    async def handle_room_join(sid: str, data: Any):
        room = clean_room((data or {}).get("room") if isinstance(data, dict) else data)
        await server.enter_room(sid, room)
        await remember_room_activity(app, room, "join")
        await server.emit("room_event", {"action": "joined", "room": room}, to=sid, ignore_queue=True)
        return {"accepted": True, "room": room}

    async def handle_room_leave(sid: str, data: Any):
        room = clean_room((data or {}).get("room") if isinstance(data, dict) else data)
        await server.leave_room(sid, room)
        await remember_room_activity(app, room, "leave")
        await server.emit("room_event", {"action": "left", "room": room}, to=sid, ignore_queue=True)
        return {"accepted": True, "room": room}

    async def handle_room_send(sid: str, data: Any):
        payload = data if isinstance(data, dict) else {}
        room = clean_room(payload.get("room"))
        message = {
            "room": room,
            "sender": clean_text(payload.get("sender"), "Anonymous")[:40],
            "text": clean_text(payload.get("text")),
        }
        await remember_room_activity(app, room, "message")
        await server.emit("room_message", message, to=room)
        return {"accepted": bool(message["text"]), "room": room}

    server.on("stream_request", handle_stream_request)
    server.on("stream_cancel", handle_stream_cancel)
    server.on("progress_request", handle_progress_request)
    server.on("chat_send", handle_chat_send)
    server.on("file_request", handle_file_request)
    server.on("room_join", handle_room_join)
    server.on("room_leave", handle_room_leave)
    server.on("room_send", handle_room_send)


def init_socketio(app: FastAPI) -> None:
    """Create the per-application Socket.IO server and ASGI wrapper."""
    settings: Settings = app.state.settings
    manager = None
    if settings.redis_url and not settings.testing:
        manager = socketio.AsyncRedisManager(settings.redis_url)
    server = socketio.AsyncServer(async_mode="asgi", client_manager=manager)
    register_handlers(server, app)
    app.state.socketio = server
    app.state.asgi = WebSocketLoggingMiddleware(socketio.ASGIApp(server, other_asgi_app=app), access_log=settings.access_log)


__all__ = ["init_socketio", "remember_room_activity", "run_progress", "stream_file", "stream_text"]
