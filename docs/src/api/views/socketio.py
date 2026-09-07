"""HTTP entry points for tasks that deliver results through Socket.IO."""

from fastapi import APIRouter, Request

from ...extensions.init_socketio import run_progress, stream_file, stream_text
from ..schemas.socketio import SocketTaskRequest, SocketTaskResponse

router = APIRouter(prefix="/api/socketio", tags=["SocketIO"])


@router.post("/tasks", response_model=SocketTaskResponse)
async def run_task(payload: SocketTaskRequest, request: Request) -> SocketTaskResponse:
    """Respond after completion so Dash running tracks the entire task."""
    server = request.app.state.socketio
    if payload.task == "stream":
        await stream_text(server, payload.socket_id, payload.locale)
    elif payload.task == "progress":
        await run_progress(server, payload.socket_id)
    else:
        await stream_file(server, payload.socket_id)
    return SocketTaskResponse()
