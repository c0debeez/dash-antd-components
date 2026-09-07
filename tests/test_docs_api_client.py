import asyncio
import json
from unittest.mock import AsyncMock

import httpx
import pytest
from fastapi.testclient import TestClient

from docs import create_app
from docs.src.api.views import g2 as g2_view
from docs.src.api.views import socketio as socketio_view
from docs.src.extensions.init_api_client import create_api_client
from docs.src.utils.api import API


def test_api_client_uses_remote_prefix_and_propagates_http_errors():
    requests = []

    def respond(request):
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(200, json={"options": {"type": "interval"}})
        return httpx.Response(503, json={"detail": "Unavailable"})

    async def run():
        async with httpx.AsyncClient(
            base_url="https://backend.example/prefix/",
            transport=httpx.MockTransport(respond),
        ) as http:
            api = API(http)
            assert await api.generate_g2("测试图表") == {"type": "interval"}
            with pytest.raises(httpx.HTTPStatusError) as failure:
                await api.generate_g2("another chart")
            assert failure.value.response.status_code == 503

    asyncio.run(run())
    assert len(requests) == 2
    assert str(requests[0].url) == "https://backend.example/prefix/api/g2/generate"
    assert json.loads(requests[0].content) == {"prompt": "测试图表"}


def test_generation_callback_traverses_http_api(monkeypatch):
    options = {"type": "interval", "data": [{"name": "A", "value": 1}]}
    generate = AsyncMock(return_value=options)
    monkeypatch.setattr(g2_view, "generate_g2_options", generate)
    app = create_app({"TESTING": True, "OPENAI_API_KEY": "test", "OPENAI_MODEL": "test-model"})
    received = []

    @app.middleware("http")
    async def record_api(request, call_next):
        if request.url.path == "/api/g2/generate":
            received.append(await request.json())
        return await call_next(request)

    output_ids = [
        ("g2-openai-result", "children"),
        ("g2-openai-message", "children"),
        ("g2-openai-code", "data"),
        ("g2-openai-view-code", "disabled"),
    ]
    with TestClient(app) as client:
        http = app.state.api_client.client
        response = client.post(
            "/_dash-update-component",
            json={
                "output": ".." + "...".join(f"{id}.{prop}" for id, prop in output_ids) + "..",
                "outputs": [{"id": id, "property": prop} for id, prop in output_ids],
                "changedPropIds": ["g2-openai-generate.n_clicks"],
                "inputs": [{"id": "g2-openai-generate", "property": "n_clicks", "value": 1}],
                "state": [
                    {"id": "g2-openai-prompt", "property": "value", "value": "Draw a chart"},
                    {"id": "usage-preferences", "property": "data", "value": {"locale": "en-us"}},
                ],
            },
        )
        assert response.status_code == 200
        result = response.json()["response"]
        assert result["g2-openai-result"]["children"]["props"]["options"] == options
        assert result["g2-openai-view-code"]["disabled"] is False
        assert not http.is_closed
    assert http.is_closed
    assert app.state.api_client is None
    assert received == [{"prompt": "Draw a chart"}]
    generate.assert_awaited_once()


def test_generation_api_validates_prompts_and_sanitizes_provider_errors(monkeypatch):
    app = create_app({"TESTING": True, "OPENAI_API_KEY": None, "OPENAI_MODEL": None})
    with TestClient(app) as client:
        assert client.post("/api/g2/generate", json={"prompt": "   "}).status_code == 422
        assert client.post("/api/g2/generate", json={"prompt": "x" * 4001}).status_code == 422
        assert client.post("/api/g2/generate", json={"prompt": "Chart"}).status_code == 503

    monkeypatch.setattr(g2_view, "generate_g2_options", AsyncMock(side_effect=ValueError("private provider response")))
    app = create_app({"TESTING": True, "OPENAI_API_KEY": "test", "OPENAI_MODEL": "test-model"})
    with TestClient(app) as client:
        response = client.post("/api/g2/generate", json={"prompt": "Chart"})
    assert response.status_code == 502
    assert response.json() == {"detail": "Chart generation failed."}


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
        assert completed == [(app.state.socketio, "socket-1", ("en-us",) if task == "stream" else ())]
        assert client.post("/api/socketio/tasks", json={"task": "invalid", "socket_id": "socket-1"}).status_code == 422


def test_configured_backend_uses_network_transport():
    app = create_app({"TESTING": True, "BACKEND_API_URL": "https://backend.example/prefix", "BACKEND_API_TIMEOUT": 45})

    async def run():
        async with create_api_client(app) as client:
            assert str(client.base_url) == "https://backend.example/prefix/"
            assert isinstance(client._transport, httpx.AsyncHTTPTransport)
            assert client.timeout.read == 45

    asyncio.run(run())
