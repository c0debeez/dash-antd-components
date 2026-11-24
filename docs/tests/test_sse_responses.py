"""Native FastAPI SSE endpoints preserve text and provide idle heartbeats."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from src.api.services.sse import sse_event
from src.api.views import examples


@pytest.mark.parametrize("method", ["GET", "POST"])
def test_native_sse_preserves_frames_and_headers(monkeypatch, method):
    frames = [sse_event(1, "中文\nsecond line\n", event="chunk"), sse_event(2, "[DONE]")]
    prompts = []

    def events(prompt):
        prompts.append(prompt)
        return iter(frames)

    monkeypatch.setattr(examples, "simulated_llm_events", events)
    app = FastAPI()
    app.include_router(examples.router)
    path = f"/api/event-source-{method.lower()}"
    with TestClient(app) as client:
        response = client.request(method, path, json={"message": "test"} if method == "POST" else None)
    assert response.status_code == 200
    assert response.text == "event: chunk\ndata: 中文\ndata: second line\ndata: \nid: 1\n\ndata: [DONE]\nid: 2\n\n"
    assert prompts == (["test"] if method == "POST" else ["请简要介绍 Server-Sent Events 的用途"])
    assert response.headers["Content-Type"] == "text/event-stream; charset=utf-8"
    assert response.headers["Cache-Control"] == "no-cache"
    assert response.headers["X-Accel-Buffering"] == "no"
    assert set(app.openapi()["paths"][path][method.lower()]["responses"]["200"]["content"]) == {"text/event-stream"}


def test_native_sse_keeps_idle_stream_alive(monkeypatch):
    monkeypatch.setattr("fastapi.routing._PING_INTERVAL", 0.01)
    monkeypatch.setattr(examples, "simulated_llm_events", lambda _: iter([sse_event(1, "ready")]))
    app = FastAPI()
    app.include_router(examples.router)

    with TestClient(app) as client:
        response = client.get("/api/event-source-get")
    assert ": ping\n\n" in response.text
    assert response.text.startswith("data: ready\nid: 1\n\n")
