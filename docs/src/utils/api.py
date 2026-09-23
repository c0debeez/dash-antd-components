"""Typed asynchronous access to backend APIs."""

from typing import TypeVar

import httpx
from pydantic import BaseModel

from ..api.schemas.socketio import SocketTask, SocketTaskRequest, SocketTaskResponse

ResponseModel = TypeVar("ResponseModel", bound=BaseModel)


class API:
    """Reuse an injected HTTP client; return validated data or raise HTTPX errors."""

    def __init__(self, client: httpx.AsyncClient) -> None:
        self.client = client

    async def post(self, path: str, payload: BaseModel, response_model: type[ResponseModel]) -> ResponseModel:
        response = await self.client.post(path, json=payload.model_dump(mode="json"))
        response.raise_for_status()
        return response_model.model_validate(response.json())

    async def run_socket_task(self, task: SocketTask, socket_id: str, locale: str = "zh-cn") -> None:
        await self.post(
            "api/socketio/tasks",
            SocketTaskRequest(task=task, socket_id=socket_id, locale=locale),
            SocketTaskResponse,
        )

    async def cancel_socket_task(self, task: SocketTask, socket_id: str) -> None:
        await self.post(
            "api/socketio/tasks/cancel",
            SocketTaskRequest(task=task, socket_id=socket_id),
            SocketTaskResponse,
        )
