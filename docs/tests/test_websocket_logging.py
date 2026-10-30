"""Unified access records for both WebSocket transports and their failures."""

import asyncio
import logging
import socket
import threading
import time

import pytest
import uvicorn
from fastapi.testclient import TestClient
from loguru import logger
from src.config import Settings
from src.extensions.init_logging import configure_logging
from src.extensions.websocket_logging import WebSocketLoggingMiddleware
from websockets.sync.client import connect

from src import asgi_app, create_app


@pytest.fixture
def records():
    messages = []
    sink = logger.add(
        messages.append,
        diagnose=False,
        backtrace=False,
        filter=lambda record: (
            record["extra"].get("event") in {"websocket_handshake", "websocket_disconnect"}
            or record["extra"].get("stdlib_logger") == "uvicorn.error"
        ),
    )
    configure_logging(Settings(), enqueue=False)
    try:
        yield messages
    finally:
        logger.remove(sink)
        configure_logging(Settings())


def run_websocket(endpoint, *, access_log=True, incoming=()):
    sent = []
    pending = iter(incoming)

    async def receive():
        return next(pending)

    async def send(message):
        sent.append(message)

    scope = {
        "type": "websocket",
        "path": "/socket.io/",
        "http_version": "1.1",
        "client": ("127.0.0.1", 12345),
        "query_string": b"EIO=4&token=secret-query",
    }
    asyncio.run(WebSocketLoggingMiddleware(endpoint, access_log=access_log)(scope, receive, send))
    return sent


def test_accepted_websocket_uses_access_format_and_retains_close_metrics(records, capsys, tmp_path):
    configure_logging(Settings(log_dir=tmp_path, log_split_files=True), enqueue=False)

    async def endpoint(scope, receive, send):
        await send({"type": "websocket.accept"})
        await send({"type": "websocket.send", "text": "private-payload"})
        assert (await receive())["code"] == 1000

    sent = run_websocket(endpoint, incoming=[{"type": "websocket.disconnect", "code": 1000}])
    assert sent[1]["text"] == "private-payload"
    logger.complete()
    assert capsys.readouterr().err == ('INFO:     127.0.0.1:12345 - "WebSocket /socket.io/ HTTP/1.1" 101 Switching Protocols\n')
    access = [item.record["extra"] for item in records]
    assert [item["event"] for item in access] == ["websocket_handshake", "websocket_disconnect"]
    assert access[0]["request_id"] == access[1]["request_id"]
    assert access[1]["close_code"] == 1000
    assert access[1]["duration_ms"] >= 0
    content = "".join(path.read_text() for path in tmp_path.glob("*.jsonl"))
    assert "secret-query" not in content
    assert "private-payload" not in content
    assert len(list(tmp_path.glob("docs-access-*.jsonl"))) == 1


@pytest.mark.parametrize("code", [1000, 1001, 1005, 1012])
def test_normal_close_only_appears_on_debug_console(records, capsys, code):
    configure_logging(Settings(log_level="DEBUG"), enqueue=False)

    async def endpoint(scope, receive, send):
        await send({"type": "websocket.accept"})
        await send({"type": "websocket.close", "code": code})

    run_websocket(endpoint)
    assert f"CLOSED (code={code})" in capsys.readouterr().err
    assert records[-1].record["level"].name == "INFO"


def test_abnormal_disconnect_is_visible_without_http_error_status(records, capsys):
    async def endpoint(scope, receive, send):
        await send({"type": "websocket.accept"})
        await receive()

    run_websocket(endpoint, incoming=[{"type": "websocket.disconnect", "code": 1006}])
    output = capsys.readouterr().err
    assert 'WARNING:  127.0.0.1:12345 - "WebSocket /socket.io/ HTTP/1.1" CLOSED (code=1006)' in output
    assert records[-1].record["extra"]["failed"] is False


def test_disconnect_before_handshake_does_not_fabricate_http_status(records, capsys):
    async def endpoint(scope, receive, send):
        await receive()

    run_websocket(endpoint, incoming=[{"type": "websocket.disconnect", "code": 1006}])
    assert len(records) == 1
    extra = records[0].record["extra"]
    assert extra["event"] == "websocket_disconnect"
    assert extra["accepted"] is False
    assert "status" not in extra
    assert "500" not in capsys.readouterr().err


@pytest.mark.parametrize(
    "denial,status",
    [
        ({"type": "websocket.close", "code": 1008}, 403),
        ({"type": "websocket.http.response.start", "status": 401, "headers": []}, 401),
    ],
)
def test_rejected_handshake_records_real_http_status(records, capsys, denial, status):
    async def endpoint(scope, receive, send):
        await send(denial)

    run_websocket(endpoint)
    assert len(records) == 1
    assert records[0].record["extra"]["status"] == status
    assert "101 Switching Protocols" not in capsys.readouterr().err


@pytest.mark.parametrize("accept", [False, True])
def test_websocket_failure_is_recorded_and_propagated(records, capsys, accept):
    async def endpoint(scope, receive, send):
        if accept:
            await send({"type": "websocket.accept"})
        raise RuntimeError("safe failure")

    with pytest.raises(RuntimeError, match="safe failure"):
        run_websocket(endpoint)
    assert records[-1].record["level"].name == "ERROR"
    output = capsys.readouterr().err
    assert ("CLOSED [failed]" if accept else "500 Internal Server Error") in output


def test_access_log_disabled_and_non_websocket_scopes_are_not_logged(records):
    async def endpoint(scope, receive, send):
        await send({"type": "websocket.accept"})
        await send({"type": "websocket.close", "code": 1000})

    run_websocket(endpoint, access_log=False)
    assert records == []

    async def passthrough(scope, receive, send):
        assert scope["type"] == "lifespan"

    async def receive():
        return {"type": "lifespan.startup"}

    async def send(message):
        pass

    asyncio.run(WebSocketLoggingMiddleware(passthrough)({"type": "lifespan"}, receive, send))
    assert records == []


def test_uvicorn_duplicates_are_suppressed_but_errors_are_kept(records, capsys):
    standard = logging.getLogger("uvicorn.error")
    standard.info('%s - "WebSocket %s" [accepted]', "127.0.0.1:12345", "/socket.io/?token=secret-query")
    standard.info("connection open")
    standard.info("connection closed")
    standard.info("connection rejected (%d %s)", 403, "Forbidden")
    assert records == []
    assert capsys.readouterr().err == ""
    standard.error("WebSocket protocol failure")
    assert "WebSocket protocol failure" in capsys.readouterr().err


def test_socketio_and_dash_websockets_share_logging_boundary(records, capsys):
    app = create_app({"TESTING": True})
    with TestClient(asgi_app(app)) as client:
        with client.websocket_connect("/socket.io/?EIO=4&transport=websocket", headers={"upgrade": "websocket"}) as websocket:
            assert websocket.receive_text().startswith("0")
            websocket.send_text("40")
            assert websocket.receive_text().startswith("40")
        with client.websocket_connect("/_dash-ws-callback", headers={"origin": "http://testserver"}):
            pass
    records = [item.record["extra"] for item in records if item.record["extra"].get("event") == "websocket_handshake"]
    assert [item["target"] for item in records] == ["/socket.io/", "/_dash-ws-callback"]
    assert all(item["status"] == 101 for item in records)
    assert "transport=" not in capsys.readouterr().err


def test_real_uvicorn_connection_has_one_sanitized_handshake_line(records, capsys):
    async def endpoint(scope, receive, send):
        await receive()
        await send({"type": "websocket.accept"})
        while (await receive())["type"] != "websocket.disconnect":
            pass

    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    port = listener.getsockname()[1]
    server = uvicorn.Server(
        uvicorn.Config(
            WebSocketLoggingMiddleware(endpoint),
            log_config=None,
            access_log=False,
            lifespan="off",
        )
    )
    thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 5
        while not server.started and thread.is_alive() and time.monotonic() < deadline:
            time.sleep(0.01)
        assert server.started
        with connect(f"ws://127.0.0.1:{port}/socket.io/?token=secret-query", proxy=None) as connection:
            connection.send("private-payload")
    finally:
        server.should_exit = True
        thread.join(timeout=10)
        listener.close()
        assert not thread.is_alive()
    output = capsys.readouterr().err
    assert output.count('"WebSocket /socket.io/ HTTP/1.1" 101 Switching Protocols') == 1
    assert "secret-query" not in output
    assert "private-payload" not in output
    assert "connection open" not in output
    assert "connection closed" not in output
