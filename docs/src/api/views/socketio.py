"""HTTP entry points for tasks that deliver results through Socket.IO."""

import asyncio

from fastapi import APIRouter, Request

from ...extensions.init_socketio import run_progress, stream_file, stream_text
from ..schemas.socketio import SocketTaskRequest, SocketTaskResponse

router = APIRouter(prefix="/api/socketio", tags=["SocketIO"])


def stream_cancellations(request: Request) -> dict[str, asyncio.Event]:
    cancellations = getattr(request.app.state, "socketio_stream_cancellations", None)
    if cancellations is None:
        cancellations = {}
        request.app.state.socketio_stream_cancellations = cancellations
    return cancellations


@router.post("/tasks", response_model=SocketTaskResponse)
async def run_task(payload: SocketTaskRequest, request: Request) -> SocketTaskResponse:
    """Respond after completion so Dash running tracks the entire task."""
    server = request.app.state.socketio
    if payload.task == "stream":
        cancellations = stream_cancellations(request)
        previous = cancellations.get(payload.socket_id)
        if previous:
            previous.set()
        cancel_event = asyncio.Event()
        cancellations[payload.socket_id] = cancel_event
        try:
            await stream_text(server, payload.socket_id, payload.locale, cancel_event)
        finally:
            if cancellations.get(payload.socket_id) is cancel_event:
                cancellations.pop(payload.socket_id, None)
        return SocketTaskResponse(status="cancelled" if cancel_event.is_set() else "completed")
    elif payload.task == "progress":
        await run_progress(server, payload.socket_id)
    else:
        await stream_file(server, payload.socket_id)
    return SocketTaskResponse()


@router.post("/tasks/cancel", response_model=SocketTaskResponse)
async def cancel_task(payload: SocketTaskRequest, request: Request) -> SocketTaskResponse:
    """Cancel the active text stream for one Socket.IO client."""
    cancel_event = stream_cancellations(request).get(payload.socket_id)
    if cancel_event:
        cancel_event.set()
    return SocketTaskResponse(status="cancelled")
