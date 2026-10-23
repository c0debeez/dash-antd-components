import asyncio
import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from dash import Input, Output, ctx, get_app, hooks
from fastapi import Request
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from src import create_app


@pytest.fixture
def mcp_client():
    with TestClient(create_app({"TESTING": True})) as client:
        yield client


def initialize(client, request_id=1):
    response = client.post(
        "/_mcp",
        json={
            "jsonrpc": "2.0",
            "id": request_id,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "pytest", "version": "1"},
            },
        },
    )
    assert response.status_code == 200
    assert isinstance(response.json(), dict)
    return response.headers["Mcp-Session-Id"]


def assert_rpc_error(response, status, code, request_id=None):
    assert response.status_code == status
    assert response.headers["content-type"].startswith("application/json")
    payload = response.json()
    assert isinstance(payload, dict)
    assert payload["jsonrpc"] == "2.0"
    assert payload["id"] == request_id
    assert payload["error"]["code"] == code
    assert payload["error"]["message"]


@pytest.mark.parametrize("body", [b"", b"{", b"\xff", b'{"jsonrpc": "2.0"} trailing'])
def test_invalid_json_returns_single_parse_error(mcp_client, body):
    response = mcp_client.post("/_mcp", content=body, headers={"Content-Type": "application/json"})
    assert_rpc_error(response, 400, -32700)


@pytest.mark.parametrize("content_type", ["text/plain", "application/octet-stream", "application/json-invalid", ""])
def test_content_type_is_checked_before_json_parsing(mcp_client, content_type):
    response = mcp_client.post("/_mcp", content="not JSON", headers={"Content-Type": content_type})
    assert_rpc_error(response, 415, -32600)


@pytest.mark.parametrize("content_type", ["application/json; charset=utf-8", "Application/JSON"])
def test_valid_json_media_types_remain_accepted(mcp_client, content_type):
    response = mcp_client.post(
        "/_mcp",
        content='{"jsonrpc":"2.0","id":1,"method":"tools/list"}',
        headers={"Content-Type": content_type},
    )
    assert response.status_code == 200
    assert response.json()["result"]["tools"]


@pytest.mark.parametrize("body", [[], None, True, "text", 123])
def test_non_object_messages_return_invalid_request(mcp_client, body):
    response = mcp_client.post("/_mcp", content=json.dumps(body), headers={"Content-Type": "application/json"})
    assert_rpc_error(response, 400, -32600)


@pytest.mark.parametrize(
    "changes",
    [
        {"jsonrpc": "1.0"},
        {"method": []},
        {"method": 1},
        {"method": ""},
        {"params": []},
        {"params": "invalid"},
        {"params": None},
    ],
)
def test_invalid_envelopes_preserve_request_id(mcp_client, changes):
    response = mcp_client.post("/_mcp", json={"jsonrpc": "2.0", "id": 0, "method": "tools/list", **changes})
    assert_rpc_error(response, 400, -32600, 0)


@pytest.mark.parametrize("request_id", [True, False, None, [], {}, 1.5])
def test_invalid_request_ids_do_not_reach_dash(mcp_client, request_id):
    response = mcp_client.post("/_mcp", json={"jsonrpc": "2.0", "id": request_id, "method": "tools/list"})
    assert_rpc_error(response, 400, -32600)


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"jsonrpc": "2.0", "id": 2},
        {"jsonrpc": "2.0", "id": 2, "result": {}, "error": {}},
    ],
)
def test_missing_message_kind_is_rejected(mcp_client, payload):
    response = mcp_client.post("/_mcp", json=payload)
    assert_rpc_error(response, 400, -32600, payload.get("id"))


@pytest.mark.parametrize(
    "payload",
    [
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 10}},
        {"jsonrpc": "2.0", "id": 10, "result": {}},
        {"jsonrpc": "2.0", "id": 10, "error": {"code": -32601, "message": "Not found"}},
    ],
)
def test_notifications_and_client_responses_are_accepted_without_a_body(mcp_client, payload):
    response = mcp_client.post("/_mcp", json=payload)
    assert response.status_code == 202
    assert response.content == b""


def test_stale_session_is_rejected_before_tool_dispatch_and_can_reinitialize(mcp_client, monkeypatch):
    initialize(mcp_client)
    from dash.mcp import _server

    original = _server._process_mcp_message

    def unexpected_dispatch(_data):
        pytest.fail("Known expired sessions must not execute tools")

    monkeypatch.setattr(_server, "_process_mcp_message", unexpected_dispatch)
    response = mcp_client.post(
        "/_mcp",
        json={"jsonrpc": "2.0", "id": "expired", "method": "tools/list"},
        headers={"Mcp-Session-Id": "old-session"},
    )
    assert_rpc_error(response, 404, -32000, "expired")
    assert "Mcp-Session-Id" not in response.headers
    monkeypatch.setattr(_server, "_process_mcp_message", original)
    session = initialize(mcp_client, 3)
    response = mcp_client.post(
        "/_mcp",
        json={"jsonrpc": "2.0", "id": 4, "method": "tools/list"},
        headers={"Mcp-Session-Id": session},
    )
    assert response.status_code == 200
    assert isinstance(response.json(), dict)
    assert response.json()["result"]["tools"]


def test_reused_session_on_a_cold_worker_never_returns_a_json_array(mcp_client):
    response = mcp_client.post(
        "/_mcp",
        json={"jsonrpc": "2.0", "id": 1, "method": "resources/list"},
        headers={"Mcp-Session-Id": "previous-worker-session"},
    )
    assert_rpc_error(response, 404, -32000, 1)
    session = initialize(mcp_client)
    response = mcp_client.post(
        "/_mcp",
        json={"jsonrpc": "2.0", "id": 2, "method": "resources/list"},
        headers={"Mcp-Session-Id": session},
    )
    assert response.status_code == 200
    assert response.json()["result"] == {"resources": []}


def test_stale_get_session_is_rejected_on_a_cold_worker(mcp_client):
    response = mcp_client.get("/_mcp", headers={"Mcp-Session-Id": "previous-worker-session"})
    assert_rpc_error(response, 404, -32000)


def test_hot_reload_invalidates_old_session_without_batched_notifications(mcp_client):
    previous = initialize(mcp_client)
    mcp_client.app.state.dash._hot_reload.hash = "reloaded-session"
    response = mcp_client.post(
        "/_mcp",
        json={"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        headers={"Mcp-Session-Id": previous},
    )
    assert_rpc_error(response, 404, -32000, 2)
    session = initialize(mcp_client, 3)
    assert session == "reloaded-session"
    response = mcp_client.post(
        "/_mcp",
        json={"jsonrpc": "2.0", "id": 4, "method": "resources/templates/list"},
        headers={"Mcp-Session-Id": session},
    )
    assert response.status_code == 200
    assert response.json()["result"] == {"resourceTemplates": []}


def test_native_recovery_batch_is_rejected_even_when_new_session_header_matches(mcp_client):
    mcp_client.app.state.dash._hot_reload.hash = "new-worker-session"
    response = mcp_client.post(
        "/_mcp",
        json={"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        headers={"Mcp-Session-Id": "new-worker-session"},
    )
    assert_rpc_error(response, 404, -32000, 2)
    assert initialize(mcp_client, 3) == "new-worker-session"


def test_concurrent_mcp_reads_do_not_mix_request_ids_or_locales(mcp_client):
    session = initialize(mcp_client)

    def read_component(index):
        locale = "zh-cn" if index % 2 else "en-us"
        response = mcp_client.post(
            "/_mcp",
            json={
                "jsonrpc": "2.0",
                "id": index,
                "method": "tools/call",
                "params": {"name": "dac_get_component", "arguments": {"component": "Button", "locale": locale}},
            },
            headers={"Mcp-Session-Id": session},
        )
        assert response.status_code == 200
        payload = response.json()
        assert payload["id"] == index
        assert payload["result"]["structuredContent"]["result"]["description"] == (
            "Button 按钮" if locale == "zh-cn" else "Button"
        )

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(read_component, range(12)))


def test_mcp_get_delete_and_non_mcp_requests_keep_their_behavior(mcp_client):
    session = initialize(mcp_client)
    headers = {"Mcp-Session-Id": session, "Accept": "text/event-stream"}
    response = mcp_client.get("/_mcp", headers=headers)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert response.text.startswith(":")
    assert mcp_client.delete("/_mcp", headers=headers).status_code == 405
    assert mcp_client.get("/_mcp", headers={"Mcp-Session-Id": "old"}).status_code == 404
    assert mcp_client.get("/_dash-layout").status_code == 200
    assert mcp_client.get("/").status_code == 200
    assert mcp_client.post("/api/not-an-mcp", content="not JSON").status_code != 500


def test_regular_dash_callback_still_reads_inputs_and_request_context():
    app = create_app({"TESTING": True})

    @app.state.dash.callback(Output("transport-test-output", "children"), Input("transport-test-input", "value"))
    def echo(value):
        return f"{value}:{ctx.headers.get('x-test')}"

    with TestClient(app) as client:
        response = client.post(
            "/_dash-update-component",
            json={
                "output": "transport-test-output.children",
                "outputs": {"id": "transport-test-output", "property": "children"},
                "changedPropIds": ["transport-test-input.value"],
                "inputs": [{"id": "transport-test-input", "property": "value", "value": "hello"}],
                "state": [],
            },
            headers={"X-Test": "request-context"},
        )
    assert response.status_code == 200
    assert response.json()["response"]["transport-test-output"]["children"] == "hello:request-context"


def test_hook_routes_still_serve_json_with_dev_tools_enabled():
    with TestClient(create_app({"TESTING": True, "DEV_TOOLS": True})) as client:
        for path in ("callbacks", "component-libraries", "hook-libraries"):
            response = client.get(f"/_dash-devtools-plus/{path}")
            assert response.status_code == 200
            assert response.headers["content-type"].startswith("application/json")
            assert isinstance(response.json(), (dict, list))


def test_mcp_guard_uses_the_configured_route_prefix(monkeypatch):
    monkeypatch.setenv("DASH_ROUTES_PATHNAME_PREFIX", "/prefixed/")
    with TestClient(create_app({"TESTING": True})) as client:
        response = client.post(
            "/prefixed/_mcp",
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
        )
        assert response.status_code == 200
        assert response.json()["result"]["tools"]
        response = client.post("/prefixed/_mcp", content="{", headers={"Content-Type": "application/json"})
        assert_rpc_error(response, 400, -32700)


@pytest.mark.parametrize("asynchronous", [False, True])
def test_native_hook_routes_read_json_without_a_request_context_patch(monkeypatch, asynchronous):
    monkeypatch.setitem(hooks._ns, "routes", list(hooks._ns.get("routes", [])))

    def echo():
        app = get_app()
        return app.backend.jsonify({"body": app.backend.request_adapter().get_json(), "title": app.title})

    async def async_echo():
        await asyncio.sleep(0)
        return echo()

    hooks.route("request-probe", methods=("POST",))(async_echo if asynchronous else echo)
    app = create_app({"TESTING": True})
    app.state.dash.title = "serving app"
    create_app({"TESTING": True}).state.dash.title = "other app"
    with TestClient(app) as client:
        response = client.post("/request-probe", json={"value": "native request context"})
    assert response.status_code == 200
    assert response.json() == {"body": {"value": "native request context"}, "title": "serving app"}


def test_native_hook_wrapper_restores_the_callers_app_context(monkeypatch):
    monkeypatch.setitem(hooks._ns, "routes", list(hooks._ns.get("routes", [])))

    @hooks.route("app-context-probe")
    def show_app():
        return {"title": get_app().title}

    app = create_app({"TESTING": True})
    app.state.dash.title = "serving app"
    create_app({"TESTING": True}).state.dash.title = "other app"
    previous_app = get_app()
    route = next(route for route in app.routes if isinstance(route, APIRoute) and route.path == "/app-context-probe")
    assert route.endpoint() == {"title": "serving app"}
    assert get_app() is previous_app


def test_native_fastapi_route_can_read_body_after_dash_parses_it():
    app = create_app({"TESTING": True})

    async def read_own_body(request: Request):
        async with asyncio.timeout(2):
            return {"body": await request.json()}

    app.state.dash._add_url("body-replay-probe", read_own_body, ["POST"])
    with TestClient(app) as client:
        response = client.post("/body-replay-probe", json={"value": "body replay"})
    assert response.status_code == 200
    assert response.json() == {"body": {"value": "body replay"}}
