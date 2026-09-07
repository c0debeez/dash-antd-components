"""Typed asynchronous access to backend APIs."""

from typing import Any, TypeVar

import httpx
from pydantic import BaseModel

from ..api.schemas.g2 import G2GenerateRequest, G2GenerateResponse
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

    async def generate_g2(self, prompt: str) -> dict[str, Any]:
        result = await self.post("api/g2/generate", G2GenerateRequest(prompt=prompt), G2GenerateResponse)
        return result.options

    async def run_socket_task(self, task: SocketTask, socket_id: str, locale: str = "zh-cn") -> None:
        await self.post(
            "api/socketio/tasks",
            SocketTaskRequest(task=task, socket_id=socket_id, locale=locale),
            SocketTaskResponse,
        )
