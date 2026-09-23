"""JSON contracts for Socket.IO example tasks."""

from typing import Literal

from pydantic import BaseModel, Field

SocketTask = Literal["stream", "progress", "file"]


class SocketTaskRequest(BaseModel):
    task: SocketTask
    socket_id: str = Field(min_length=1, max_length=128)
    locale: str = Field(default="zh-cn", max_length=20)


class SocketTaskResponse(BaseModel):
    status: Literal["completed", "cancelled"] = "completed"
