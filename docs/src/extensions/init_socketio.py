"""Async Socket.IO integration for the documentation application."""

from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from typing import Any

import socketio
from fastapi import FastAPI
from redis.exceptions import RedisError

from ..config import Settings

ROOM_PATTERN = re.compile(r"[^a-zA-Z0-9:_-]")
MAX_TEXT_LENGTH = 500
MAX_ROOM_LENGTH = 64
LOGGER = logging.getLogger(__name__)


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
        LOGGER.warning("Unable to update the Socket.IO room activity key", exc_info=True)


async def stream_text(server: socketio.AsyncServer, sid: str, locale: str) -> None:
    """Stream localized text to one connected client."""
    if locale == "en-us":
        text = (
            "The application first validates the request and gathers the relevant runtime context. "
            "It then streams partial results as soon as they are available, so the interface remains responsive "
            "without repeatedly polling the server.\n\n"
            "For production workloads, attach a sequence number to every chunk, keep reconnects idempotent, "
            "and move long-running generation to a background worker. The final event should include completion "
            "metadata so the client can distinguish a finished response from an interrupted connection."
        )
    else:
        text = (
            "应用会先校验请求并收集相关运行上下文，然后在部分结果可用时立即分块推送，"
            "让页面无需反复轮询服务端也能持续呈现生成过程。\n\n"
            "在生产环境中，建议为每个分块保留递增序号，保证断线重连后的处理具有幂等性，"
            "并将耗时较长的生成任务交给后台工作进程。最后一个事件应携带完成信息，"
            "以便浏览器区分正常结束和连接意外中断。"
        )
    chunks = [text[index : index + 12] for index in range(0, len(text), 12)]
    for index, chunk in enumerate(chunks, start=1):
        await server.emit("stream_chunk", {"text": chunk, "index": index}, to=sid, ignore_queue=True)
        await asyncio.sleep(0.08)
    await server.emit("stream_complete", {"chunks": len(chunks)}, to=sid, ignore_queue=True)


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
    await server.emit("job_status", {"status": "running"}, to=sid, ignore_queue=True)
    for value, stage in stages:
        await server.emit("job_progress", {"percent": value, "stage": stage}, to=sid, ignore_queue=True)
        await asyncio.sleep(0.3)
    await server.emit("job_status", {"status": "completed"}, to=sid, ignore_queue=True)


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
            ignore_queue=True,
        )
        await asyncio.sleep(0.05)
    await server.emit(
        "file_complete",
        {"transferId": transfer_id, "filename": "socketio-data.csv"},
        to=sid,
        ignore_queue=True,
    )


def register_handlers(server: socketio.AsyncServer, app: FastAPI) -> None:  # noqa: C901
    """Register the default-namespace documentation events."""

    async def connect(sid: str, environ: dict[str, Any], auth: Any = None):
        del environ
        await server.emit(
            "welcome",
            {"message": "Socket.IO connected", "authenticated": bool(auth)},
            to=sid,
            ignore_queue=True,
        )

    async def handle_echo(sid: str, data: Any):
        payload = data if isinstance(data, dict) else {"value": data}
        await server.emit("echo", {"socketId": sid, **payload}, to=sid, ignore_queue=True)
        return {"accepted": True, "receivedEvent": "echo"}

    async def handle_stream_request(sid: str, data: Any = None):
        payload = data if isinstance(data, dict) else {}
        server.start_background_task(stream_text, server, sid, clean_text(payload.get("locale"), "zh-cn"))
        return {"accepted": True}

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

    server.on("connect", connect)
    server.on("echo", handle_echo)
    server.on("stream_request", handle_stream_request)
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
    app.state.asgi = socketio.ASGIApp(server, other_asgi_app=app)


__all__ = ["init_socketio", "remember_room_activity", "run_progress", "stream_file", "stream_text"]
