"""Regression coverage for the docs integration with Dash 4.5."""

import asyncio
import gzip
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest
from dash import Dash, Input, Output, html, set_props
from dash.exceptions import PreventUpdate
from fastapi.testclient import TestClient
from src.callbacks.data_entry import form_lists
from src.extensions.compression import DashCompressionMiddleware
from uvicorn import Config
from uvicorn.supervisors.watchfilesreload import FileFilter

from src import create_app


def test_side_updates_survive_prevent_update():
    server = create_app({"TESTING": True})
    app = server.state.dash
    app.layout = html.Div([html.Button("Update", id="trigger"), html.Div(id="side"), html.Div(id="output")])

    @app.callback(Output("output", "children"), Input("trigger", "n_clicks"))
    def update(_):
        set_props("side", {"children": "updated"})
        raise PreventUpdate

    with TestClient(server) as client:
        response = client.post(
            "/_dash-update-component",
            json={
                "output": "output.children",
                "outputs": {"id": "output", "property": "children"},
                "inputs": [{"id": "trigger", "property": "n_clicks", "value": 1}],
                "state": [],
                "changedPropIds": ["trigger.n_clicks"],
            },
        )
    assert response.status_code == 200
    assert response.json()["sideUpdate"] == {"side": {"children": "updated"}}
    assert not response.json().get("response")


def test_concurrent_cold_requests_initialize_dash_without_eager_setup():
    app = create_app({"TESTING": True})
    paths = ["/", "/_dash-layout", "/_dash-dependencies"] * 4
    with TestClient(app) as client, ThreadPoolExecutor(max_workers=12) as executor:
        responses = list(executor.map(client.get, paths))
        for path, response in zip(paths, responses, strict=True):
            assert response.status_code == 200
            if path != "/":
                assert response.json()
        layout = client.get("/_dash-layout").content
        assert layout == client.get("/_dash-layout").content
    assets = app.state.dash.config.assets_folder
    assert assets and Path(assets).is_dir()


def test_user_list_patches_preserve_existing_inputs(monkeypatch):
    app = Dash(__name__)
    form_lists.register_nested_callbacks(app)
    callback = app.callback_map["..form-users-state.data...form-users-list.children.."]["callback"].__wrapped__
    monkeypatch.setattr(form_lists, "ctx", SimpleNamespace(triggered_id="form-users-add"))
    initial = {"ids": [2, 5], "nextId": 6}
    state, patch = callback(1, [0, 0], initial)
    assert initial == {"ids": [2, 5], "nextId": 6}
    assert state == {"ids": [2, 5, 6], "nextId": 7}
    operations = patch.to_plotly_json()["operations"]
    assert [op["operation"] for op in operations] == ["Append"]
    assert operations[0]["location"] == []

    monkeypatch.setattr(form_lists, "ctx", SimpleNamespace(triggered_id={"type": "form-users-remove", "index": 5}))
    with pytest.raises(PreventUpdate):
        callback(1, [0, 0, 0], state)
    state, patch = callback(1, [0, 1, 0], state)
    assert state == {"ids": [2, 6], "nextId": 7}
    assert patch.to_plotly_json()["operations"] == [{"operation": "Delete", "location": [1], "params": {}}]


def test_reload_filters_keep_application_sources_and_skip_test_edits():
    root = Path(__file__).resolve().parents[1]
    config = Config(
        "app:app",
        reload=True,
        reload_dirs=[str(root)],
        reload_excludes=[str(root / name) for name in ("tests", "scripts", "public") if (root / name).is_dir()],
    )
    include = FileFilter(config)
    assert include(root / "app.py")
    assert include(root / "src/callbacks/data_entry/form.py")
    assert not include(root / "tests/test_docs_examples.py")
    assert not include(root / "scripts/subset_font.py")


def test_ndjson_first_frame_reaches_client_before_stream_finishes():
    async def check():
        first_frame = asyncio.Event()
        finish = asyncio.Event()
        messages = []
        chunk = b'{"response":{}}\n' * 200

        async def app(scope, receive, send):
            await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", b"application/x-ndjson")]})
            await send({"type": "http.response.body", "body": chunk, "more_body": True})
            await finish.wait()
            await send({"type": "http.response.body", "body": b'{"done":true}\n', "more_body": False})

        async def receive():
            return {"type": "http.request", "body": b""}

        async def send(message):
            messages.append(message)
            if message["type"] == "http.response.body":
                first_frame.set()

        task = asyncio.create_task(
            DashCompressionMiddleware(app)(
                {"type": "http", "path": "/_dash-update-component", "headers": [(b"accept-encoding", b"gzip")]},
                receive,
                send,
            )
        )
        try:
            await asyncio.wait_for(first_frame.wait(), timeout=2)
            assert not task.done()
            assert b"content-encoding" not in dict(messages[0]["headers"])
            assert messages[1]["body"] == chunk
        finally:
            finish.set()
            await asyncio.wait_for(task, timeout=2)

    asyncio.run(check())


def test_large_complex_form_accepts_gzipped_callback_requests():
    app = create_app({"TESTING": True})
    callback = app.state.dash.callback_map["form-complex-output.code"]
    assert callback["compress_payload"] is True
    assert callback["compress_threshold"] == 5000
    name = "example" * 1000
    inputs = [
        {"items": [{"id": 0, "subIds": [], "nextSubId": 0}], "nextId": 1},
        [name],
        [],
        [],
    ]
    states = [[{"type": "form-complex-name", "index": 0}], []]
    payload = {
        "output": "form-complex-output.code",
        "outputs": {"id": "form-complex-output", "property": "code"},
        "inputs": [dict(item, value=value) for item, value in zip(callback["inputs"], inputs, strict=True)],
        "state": [dict(item, value=value) for item, value in zip(callback["state"], states, strict=True)],
        "changedPropIds": ["form-complex-state.data"],
    }
    with TestClient(app) as client:
        plain = client.post("/_dash-update-component", json=payload)
        compressed = client.post(
            "/_dash-update-component",
            content=gzip.compress(json.dumps(payload).encode()),
            headers={"Content-Type": "application/json", "Content-Encoding": "gzip"},
        )
        assert plain.status_code == compressed.status_code == 200
        assert plain.json() == compressed.json()
        assert name in compressed.json()["response"]["form-complex-output"]["code"]
