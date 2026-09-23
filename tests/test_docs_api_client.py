import asyncio
import json
from unittest.mock import AsyncMock

import httpx
import pytest
from fastapi.testclient import TestClient

from docs import create_app
from docs.src.api.services import chart as chart_service
from docs.src.api.views import chart as chart_view
from docs.src.api.views import socketio as socketio_view
from docs.src.extensions.init_api_client import create_api_client
from docs.src.utils.api import API


def test_api_client_uses_remote_prefix_and_propagates_http_errors():
    requests = []

    def respond(request):
        requests.append(request)
        if len(requests) <= 2:
            status = "cancelled" if request.url.path.endswith("/cancel") else "completed"
            return httpx.Response(200, json={"status": status})
        return httpx.Response(503, json={"detail": "Unavailable"})

    async def run():
        async with httpx.AsyncClient(
            base_url="https://backend.example/prefix/",
            transport=httpx.MockTransport(respond),
        ) as http:
            api = API(http)
            await api.run_socket_task("stream", "socket-1")
            await api.cancel_socket_task("stream", "socket-1")
            with pytest.raises(httpx.HTTPStatusError) as failure:
                await api.run_socket_task("stream", "socket-2")
            assert failure.value.response.status_code == 503

    asyncio.run(run())
    assert len(requests) == 3
    assert str(requests[0].url) == "https://backend.example/prefix/api/socketio/tasks"
    assert json.loads(requests[0].content) == {"task": "stream", "socket_id": "socket-1", "locale": "zh-cn"}
    assert str(requests[1].url) == "https://backend.example/prefix/api/socketio/tasks/cancel"


def test_chart_generation_uses_post_event_source_api(monkeypatch):
    options = {"type": "interval", "data": [{"name": "A", "value": 1}]}

    async def generate(prompt, client, settings):
        del client, settings
        yield f"data: {json.dumps(options)}\n\n"

    monkeypatch.setattr(chart_view, "generate_chart_events", generate)
    app = create_app({"TESTING": True, "OPENAI_API_KEY": "test", "OPENAI_MODEL": "test-model"})
    received = []

    @app.middleware("http")
    async def record_api(request, call_next):
        if request.url.path == "/api/chart/generate":
            received.append(await request.json())
        return await call_next(request)

    with TestClient(app) as client:
        with client.stream("POST", "/api/chart/generate", json={"prompt": "Draw a chart"}) as response:
            body = b"".join(response.iter_bytes())
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "text/event-stream; charset=utf-8"
        assert json.dumps(options).encode() in body
    assert received == [{"prompt": "Draw a chart"}]


def test_generation_api_validates_prompts_and_sanitizes_provider_errors(monkeypatch):
    app = create_app({"TESTING": True, "OPENAI_API_KEY": None, "OPENAI_MODEL": None})
    with TestClient(app) as client:
        assert client.post("/api/chart/generate", json={"prompt": "   "}).status_code == 422
        assert client.post("/api/chart/generate", json={"prompt": "x" * 4001}).status_code == 422
        response = client.post("/api/chart/generate", json={"prompt": "Chart"})
        assert response.status_code == 200
        assert b"event: llm-error" in response.content

    monkeypatch.setattr(chart_service, "generate_chart_options", AsyncMock(side_effect=ValueError("private provider response")))
    app = create_app({"TESTING": True, "OPENAI_API_KEY": "test", "OPENAI_MODEL": "test-model"})
    with TestClient(app) as client:
        response = client.post("/api/chart/generate", json={"prompt": "Chart"})
    assert response.status_code == 200
    assert b"event: llm-error" in response.content
    assert b"private provider response" not in response.content


@pytest.mark.parametrize("task,handler", [("stream", "stream_text"), ("progress", "run_progress"), ("file", "stream_file")])
def test_socket_task_http_response_waits_for_completion(monkeypatch, task, handler):
    completed = []

    async def run(server, sid, *args):
        await asyncio.sleep(0)
        completed.append((server, sid, args))

    monkeypatch.setattr(socketio_view, handler, run)
    app = create_app({"TESTING": True})
    with TestClient(app) as client:
        response = client.post("/api/socketio/tasks", json={"task": task, "socket_id": "socket-1", "locale": "en-us"})
        assert response.status_code == 200
        assert response.json() == {"status": "completed"}
        assert len(completed) == 1
        server, socket_id, args = completed[0]
        assert server is app.state.socketio
        assert socket_id == "socket-1"
        if task == "stream":
            locale, cancel_event = args
            assert locale == "en-us"
            assert isinstance(cancel_event, asyncio.Event)
            assert not cancel_event.is_set()
        else:
            assert args == ()
        assert client.post("/api/socketio/tasks", json={"task": "invalid", "socket_id": "socket-1"}).status_code == 422


def test_socket_task_cancel_endpoint_signals_the_active_stream():
    app = create_app({"TESTING": True})
    cancel_event = asyncio.Event()
    app.state.socketio_stream_cancellations = {"socket-1": cancel_event}

    with TestClient(app) as client:
        response = client.post(
            "/api/socketio/tasks/cancel",
            json={"task": "stream", "socket_id": "socket-1"},
        )

    assert response.status_code == 200
    assert response.json() == {"status": "cancelled"}
    assert cancel_event.is_set()


def test_configured_backend_uses_network_transport():
    app = create_app({"TESTING": True, "BACKEND_API_URL": "https://backend.example/prefix", "BACKEND_API_TIMEOUT": 45})

    async def run():
        async with create_api_client(app) as client:
            assert str(client.base_url) == "https://backend.example/prefix/"
            assert isinstance(client._transport, httpx.AsyncHTTPTransport)
            assert client.timeout.read == 45

    asyncio.run(run())
