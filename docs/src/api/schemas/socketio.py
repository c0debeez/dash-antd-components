"""JSON contracts for Socket.IO example tasks."""

from typing import Literal

from pydantic import BaseModel, Field

SocketTask = Literal["stream", "progress", "file"]


class SocketTaskRequest(BaseModel):
    """Task delivered to an existing Socket.IO connection."""

    task: SocketTask = Field(description="Task kind: text stream, progress, or file.")
    socket_id: str = Field(min_length=1, max_length=128, description="Identifier of a connected Socket.IO client.")
    locale: str = Field(default="zh-cn", max_length=20, description="Language of the streamed demonstration.")


class SocketTaskResponse(BaseModel):
    """Completion status of the Socket.IO task."""

    status: Literal["completed", "cancelled"] = Field(default="completed", description="Final task status.")
