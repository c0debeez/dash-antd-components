"""Logging configuration, request isolation and streaming contracts."""

import asyncio
import gzip
import io
import json
import logging
import os
import sys
import time
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient
from loguru import logger
from src.config import DOCS_ROOT, Settings, load_settings
from src.extensions import init_logging
from src.extensions.init_logging import InterceptHandler, RequestLoggingMiddleware, configure_logging, redirect_logger
from starlette.responses import StreamingResponse


@pytest.fixture
def records():
    messages = []
    sink = logger.add(messages.append, diagnose=False, backtrace=False)
    try:
        yield messages
    finally:
        logger.remove(sink)


def log_http_response(path, *, route=None, status=200, method="GET", complete=True, content_type=None, **middleware_options):
    async def endpoint(scope, receive, send):
        headers = [(b"content-type", content_type.encode("ascii"))] if content_type else []
        await send({"type": "http.response.start", "status": status, "headers": headers})
        if complete:
            await send({"type": "http.response.body", "body": b""})

    async def receive():
        raise AssertionError("Access logging must not read the request body")

    async def send(message):
        pass

    scope = {"type": "http", "method": method, "path": path, "route": SimpleNamespace(path=route or path)}
    asyncio.run(RequestLoggingMiddleware(endpoint, **middleware_options)(scope, receive, send))


def test_configuration_is_idempotent_and_keeps_external_sinks(records, capsys):
    settings = Settings(log_level="WARNING")
    try:
        configure_logging(settings)
        first_sinks = init_logging._sink_ids.copy()
        configure_logging(settings)
        assert init_logging._sink_ids == first_sinks
        assert len(first_sinks) == 1
        assert sum(isinstance(handler, InterceptHandler) for handler in logging.getLogger().handlers) == 1
        logger.warning("one application warning")
        logger.info("hidden below configured level")
        logger.complete()
        output = capsys.readouterr().err
        assert output == "WARNING:  one application warning\n"
        assert any(item.record["message"] == "one application warning" for item in records)
    finally:
        configure_logging(Settings())


def test_standard_logging_preserves_source_level_and_traceback(records, capsys):
    configure_logging(Settings())
    secret_local_value = "do-not-dump-local-variables"  # noqa: S105 - diagnostic suppression test sentinel.
    try:
        raise ValueError("safe error detail")
    except ValueError:
        logging.getLogger("uvicorn.error").exception("standard failure")
    logger.complete()
    matches = [item.record for item in records if item.record["message"] == "standard failure"]
    assert len(matches) == 1
    assert matches[0]["level"].name == "ERROR"
    assert matches[0]["function"] == "test_standard_logging_preserves_source_level_and_traceback"
    assert matches[0]["extra"]["stdlib_logger"] == "uvicorn.error"
    assert matches[0]["exception"].type is ValueError
    output = capsys.readouterr().err
    assert "ValueError: safe error detail" in output
    assert secret_local_value not in output
    logging.getLogger("uvicorn.access").info("duplicate access entry")
    assert not any(item.record["message"] == "duplicate access entry" for item in records)


def test_settings_accept_documented_environment_names(monkeypatch):
    monkeypatch.setenv("LOG_DIR", "logs")
    monkeypatch.setenv("LOG_ROTATION_MB", "25")
    monkeypatch.setenv("LOG_RETENTION_DAYS", "7")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("ACCESS_LOG", "false")
    monkeypatch.setenv("ACCESS_LOG_SLOW_MS", "250")
    settings = load_settings()
    assert str(settings.log_dir) == "logs"
    assert (settings.log_rotation_mb, settings.log_retention_days) == (25, 7)
    assert (settings.log_level, settings.access_log) == ("DEBUG", False)
    assert settings.access_log_slow_ms == 250
    with pytest.raises(ValueError):
        Settings.model_validate({"log_rotation_mb": 0})
    with pytest.raises(ValueError):
        Settings.model_validate({"log_retention_days": 0})
    with pytest.raises(ValueError):
        Settings.model_validate({"access_log_slow_ms": 0})


@pytest.mark.parametrize("status", [200, 304])
@pytest.mark.parametrize(
    "path,route,kind,prefix",
    [
        ("/_reload-hash", "/_reload-hash", "poll", "/"),
        ("/_dash-devtools-plus/server-metrics", "/_dash-devtools-plus/server-metrics", "poll", "/"),
        ("/_favicon.ico", "/_favicon.ico", "asset", "/"),
        ("/assets/app.js", "/assets/{path:path}", "asset", "/"),
        (
            "/_dash-component-suites/package/component.js",
            "/_dash-component-suites/{package_name}/{fingerprinted_path:path}",
            "asset",
            "/",
        ),
        ("/docs/_reload-hash", "/docs/_reload-hash", "poll", "/docs/"),
    ],
)
def test_quiet_successes_still_reach_json_files(tmp_path, capsys, status, path, route, kind, prefix):
    try:
        configure_logging(Settings(log_dir=tmp_path))
        log_http_response(path, route=route, status=status, route_prefix=prefix)
        logger.complete()
        assert capsys.readouterr().err == ""
        content = (tmp_path / f"docs-{os.getpid()}.jsonl").read_text(encoding="utf-8")
        items = [json.loads(line)["record"] for line in content.splitlines()]
        assert len(items) == 1
        assert items[0]["extra"]["event"] == "http_request"
        assert items[0]["extra"]["request_kind"] == kind
        assert items[0]["extra"]["status"] == status
        assert items[0]["extra"]["completed"] is True
    finally:
        configure_logging(Settings())


def test_debug_console_shows_successful_polling(capsys):
    try:
        configure_logging(Settings(log_level="DEBUG"))
        log_http_response("/_reload-hash")
        logger.complete()
        output = capsys.readouterr().err
        assert 'INFO:     - - "GET /_reload-hash HTTP/1.1" 200 OK' in output
        assert "request=" not in output
        assert "completed=True" not in output
    finally:
        configure_logging(Settings())


@pytest.mark.parametrize("status,level", [(404, "WARNING"), (500, "ERROR")])
def test_asset_failures_are_visible_on_console(records, capsys, status, level):
    configure_logging(Settings())
    log_http_response("/assets/private-input.js", route="/assets/{path:path}", status=status)
    logger.complete()
    output = capsys.readouterr().err
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    assert f"{level}:" in output
    assert f'"GET /assets/* HTTP/1.1" {status}' in output
    assert "request=" not in output
    assert "private-input" not in output
    assert summary["level"].name == level


def test_slow_poll_is_visible_with_duration_and_request_id(records, capsys, monkeypatch):
    configure_logging(Settings())
    times = iter([0.0, 0.125])
    monkeypatch.setattr(init_logging, "perf_counter", lambda: next(times))
    log_http_response("/_reload-hash", slow_request_ms=100)
    logger.complete()
    output = capsys.readouterr().err
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    assert 'WARNING:  - - "GET /_reload-hash HTTP/1.1" 200 OK' in output
    assert summary["extra"]["slow"] is True
    assert summary["extra"]["duration_ms"] == 125.0


def test_incomplete_poll_is_visible_on_console(records, capsys):
    configure_logging(Settings())
    log_http_response("/_reload-hash", complete=False)
    logger.complete()
    output = capsys.readouterr().err
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    assert summary["level"].name == "WARNING"
    assert 'WARNING:  - - "GET /_reload-hash HTTP/1.1" 200 OK' in output
    assert summary["extra"]["completed"] is False


def test_normal_dash_callbacks_are_json_only_on_info_console(records, capsys):
    configure_logging(Settings())
    log_http_response("/_dash-update-component", method="POST")
    logger.complete()
    output = capsys.readouterr().err
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    assert output == ""
    assert summary["extra"]["request_kind"] == "callback"
    assert summary["level"].name == "INFO"


@pytest.mark.parametrize("content_type", ["text/event-stream; charset=utf-8", "application/x-ndjson"])
def test_stream_lifetime_is_not_reported_as_a_slow_request(records, capsys, monkeypatch, content_type):
    configure_logging(Settings())
    times = iter([0.0, 0.005, 2.0])
    monkeypatch.setattr(init_logging, "perf_counter", lambda: next(times))
    log_http_response("/api/stream", content_type=content_type)
    logger.complete()
    output = capsys.readouterr().err
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    assert output == 'INFO:     - - "GET /api/stream HTTP/1.1" 200 OK\n'
    assert '"GET /api/stream HTTP/1.1" 200 OK' in output
    assert summary["level"].name == "INFO"
    assert summary["extra"]["streaming"] is True
    assert summary["extra"]["duration_ms"] == 2000.0
    assert summary["extra"]["slow"] is False


@pytest.mark.parametrize(
    "path,route,prefix,expected",
    [
        ("/", "{path:path}", "/", "/"),
        ("/components/button", "{path:path}", "/", "/components/button"),
        ("/missing-page", "{path:path}", "/", "/missing-page"),
        ("/items/private-item", "/items/{item_id}", "/", "/items/{item_id}"),
        ("/docs/components/button", "/docs/{path:path}", "/docs/", "/docs/components/button"),
    ],
)
def test_document_paths_are_visible_but_business_parameters_use_route_templates(records, path, route, prefix, expected):
    log_http_response(
        path,
        route=route,
        route_prefix=prefix,
        page_paths=frozenset({"/components/button", "/docs/components/button"}),
    )
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    assert summary["extra"]["target"] == expected
    assert "private-" not in str(summary)


@pytest.mark.parametrize(
    "path,expected",
    [
        ("/docs", "/docs"),
        ("/docs%0AERROR", "/docs%0AERROR"),
        ("/components/missing?token=private#secret", "/components/missing"),
        ("/password=private", "/password%3D%5BREDACTED%5D"),
        ("https://host/private", None),
        ("//host/private", None),
    ],
)
def test_missing_page_paths_are_sanitized_without_losing_the_address(path, expected):
    assert init_logging._safe_page_path(path) == expected


def test_interactive_console_uses_requested_colors(monkeypatch):
    class Terminal(io.StringIO):
        def isatty(self):
            return True

    terminal = Terminal()
    try:
        with monkeypatch.context() as context:
            context.setattr(sys, "stderr", terminal)
            context.delenv("NO_COLOR", raising=False)
            context.setenv("TERM", "xterm")
            configure_logging(Settings())
            logger.info("colored message")
            logger.complete()
            output = terminal.getvalue()
            assert "\x1b[32m" in output
            assert "colored message" in output
            assert "INFO" in output
    finally:
        configure_logging(Settings())


def test_json_file_keeps_metadata_without_changing_console_format(tmp_path, capsys):
    settings = Settings(log_dir=tmp_path)
    try:
        configure_logging(settings)
        first_sinks = init_logging._sink_ids.copy()
        configure_logging(settings)
        assert init_logging._sink_ids == first_sinks
        assert len(first_sinks) == 2
        with logger.contextualize(request_id="file-request-id"):
            logger.bind(status=200, duration_ms=1.25).info("structured request")
        try:
            raise ValueError("safe error detail")
        except ValueError:
            logger.opt(exception=True).error("handled file error")
        logger.complete()
        filename = tmp_path / f"docs-{os.getpid()}.jsonl"
        content = filename.read_text(encoding="utf-8")
        output = [json.loads(line)["record"] for line in content.splitlines()]
        assert len(output) == 2
        assert output[0]["extra"] == {"request_id": "file-request-id", "status": 200, "duration_ms": 1.25}
        assert output[0]["process"]["id"] == os.getpid()
        assert output[1]["exception"]["type"] == "ValueError"
        assert "ValueError: safe error detail" in json.loads(content.splitlines()[1])["text"]
        assert "\x1b" not in content
        if os.name == "posix":
            assert filename.stat().st_mode & 0o007 == 0
        console = capsys.readouterr().err
        assert "INFO:     structured request\n" in console
        assert "file-request-id" not in console
    finally:
        configure_logging(Settings())


def test_json_files_rotate_and_keep_each_record(tmp_path, monkeypatch):
    expired = tmp_path / f"docs-{os.getpid()}.2000-01-01_00-00-00_000000.jsonl"
    expired.touch()
    old_time = time.time() - 30 * 86400
    os.utime(expired, (old_time, old_time))
    try:
        with monkeypatch.context() as context:
            context.setattr(init_logging, "_write_stderr", lambda message: None)
            configure_logging(Settings(log_dir=tmp_path, log_rotation_mb=1))
            for sequence in range(3):
                logger.bind(sequence=sequence).info("{}", "x" * 260_000)
            logger.complete()
            assert not expired.exists()
            files = list(tmp_path.glob("*.jsonl"))
            assert len(files) > 1
            sequences = [
                json.loads(line)["record"]["extra"]["sequence"]
                for filename in files
                for line in filename.read_text(encoding="utf-8").splitlines()
            ]
            assert sorted(sequences) == [0, 1, 2]
    finally:
        configure_logging(Settings())


def test_invalid_file_sink_does_not_replace_working_configuration(tmp_path, monkeypatch, capsys):
    configure_logging(Settings())
    configuration = init_logging._configuration
    sink_ids = init_logging._sink_ids.copy()

    def denied(filename, flags):
        raise PermissionError("test denied")

    with monkeypatch.context() as context:
        context.setattr(init_logging, "_open_log_file", denied)
        with pytest.raises(PermissionError, match="test denied"):
            configure_logging(Settings(log_dir=tmp_path))
    assert init_logging._configuration == configuration
    assert init_logging._sink_ids == sink_ids
    logger.info("configuration preserved")
    logger.complete()
    assert capsys.readouterr().err.count("configuration preserved") == 1


def test_testing_disables_json_files_and_relative_paths_use_docs_root(tmp_path):
    try:
        configure_logging(Settings(log_dir=tmp_path / "disabled", testing=True))
        logger.info("no test file")
        logger.complete()
        assert len(init_logging._sink_ids) == 1
        assert not (tmp_path / "disabled").exists()
        relative = os.path.relpath(tmp_path / "relative", DOCS_ROOT)
        configure_logging(Settings.model_validate({"log_dir": relative}))
        logger.info("relative path")
        logger.complete()
        assert list((tmp_path / "relative").glob("*.jsonl"))
    finally:
        configure_logging(Settings())


def test_dash_logger_uses_only_loguru_handlers(records, capsys):
    from dash import Dash

    configure_logging(Settings(log_level="DEBUG"))
    try:
        app = Dash(__name__, add_log_handler=False)
        redirect_logger(app.logger)
        assert not app.logger.handlers
        assert app.logger.propagate is True
        assert app.logger.level == logging.NOTSET
        app.logger.debug("Dash internal %s", "debug")
        app.logger.info("Dash internal %s", "info")
        logger.complete()
        emitted = [item.record for item in records if item.record["message"].startswith("Dash internal ")]
        assert [item["message"] for item in emitted] == ["Dash internal debug", "Dash internal info"]
        assert all(item["extra"]["stdlib_logger"] == "dash.dash" for item in emitted)
        output = capsys.readouterr().err
        assert output.count("Dash internal info") == 1
        assert "INFO:     Dash internal info\n" in output
    finally:
        configure_logging(Settings())


def test_app_lifecycle_and_requests_reach_json_files(tmp_path):
    from src import create_app

    try:
        app = create_app({"LOG_DIR": tmp_path, "REDIS_URL": None, "BACKEND_API_URL": None, "DEV_TOOLS": True})
        assert not app.state.dash.logger.handlers
        assert app.state.dash.logger.level == logging.NOTSET
        with TestClient(app) as client:
            response = client.get("/api/openapi.json")
            assert response.status_code == 200
        content = (tmp_path / f"docs-{os.getpid()}.jsonl").read_text(encoding="utf-8")
        records = [json.loads(line)["record"] for line in content.splitlines()]
        assert sum(item["message"] == "Documentation application started" for item in records) == 1
        assert sum(item["message"] == "Documentation application stopped" for item in records) == 1
        requests = [item for item in records if item["extra"].get("request_id") == response.headers["x-request-id"]]
        assert len(requests) == 1
        assert requests[0]["extra"]["status"] == 200
        assert requests[0]["extra"]["route"] == "/api/openapi.json"
        assert requests[0]["extra"]["target"] == "/api/openapi.json"
    finally:
        configure_logging(Settings())


def test_starlette_routes_and_mounts_keep_templates_and_hide_parameters(records, tmp_path):
    from starlette.responses import JSONResponse
    from starlette.staticfiles import StaticFiles

    app = FastAPI()
    app.add_middleware(RequestLoggingMiddleware, routes=app.routes, route_prefix="/proxy")

    async def item(request):
        return JSONResponse({"ok": True})

    # Plain Route, unlike APIRoute, does not populate scope['route'].
    app.add_route("/items/{item_id}", item, methods=["GET"])
    (tmp_path / "example.js").write_text("// example", encoding="utf-8")
    app.mount("/assets", StaticFiles(directory=tmp_path))
    with TestClient(app, root_path="/proxy") as client:
        responses = [
            client.get("/proxy/openapi.json?token=secret-query"),
            client.get("/proxy/items/private-item"),
            client.post("/proxy/items/private-item"),
            client.get("/proxy/assets/example.js"),
            client.get("/proxy/assets/missing.js"),
        ]
    assert [response.status_code for response in responses] == [200, 200, 405, 200, 404]
    summaries = [item.record["extra"] for item in records if item.record["extra"].get("event") == "http_request"]
    assert [item["route"] for item in summaries] == [
        "/openapi.json",
        "/items/{item_id}",
        "/items/{item_id}",
        "/assets/{path:path}",
        "/assets/{path:path}",
    ]
    assert [item["target"] for item in summaries][-2:] == ["/proxy/assets/*", "/proxy/assets/*"]
    assert "private-item" not in str(summaries)
    assert "secret-query" not in str(summaries)


def test_docs_request_routes_cover_openapi_assets_and_dash_bootstrap(records, capsys):
    from src import create_app

    app = create_app({"TESTING": True, "REDIS_URL": None, "BACKEND_API_URL": None, "DEV_TOOLS": True})
    paths = ["/docs", "/api/openapi.json", "/assets/js/openapi.js", "/_dash-layout", "/_dash-dependencies", "/_reload-hash"]
    try:
        with TestClient(app) as client:
            responses = [client.get(path) for path in paths]
        assert all(response.status_code == 200 for response in responses)
        summaries = [item.record["extra"] for item in records if item.record["extra"].get("event") == "http_request"]
        assert [item["target"] for item in summaries] == [
            "/docs",
            "/api/openapi.json",
            "/assets/*",
            "/_dash-layout",
            "/_dash-dependencies",
            "/_reload-hash",
        ]
        assert all(item["route"] != "<unmatched>" for item in summaries)
        logger.complete()
        console = capsys.readouterr().err
        assert '"GET /api/openapi.json HTTP/1.1" 200 OK' in console
        assert "<unmatched>" not in console
        assert '"GET /assets/' not in console
    finally:
        configure_logging(Settings())


def test_request_ids_are_isolated_and_access_logs_omit_sensitive_input(records):
    app = FastAPI()
    app.add_middleware(RequestLoggingMiddleware)

    @app.get("/items/{item_id}")
    async def item(item_id: str):
        await asyncio.sleep(0)
        logger.info("inside asynchronous request")
        return {"ok": True}

    @app.get("/sync")
    def sync_item():
        logger.info("inside threaded request")
        return {"ok": True}

    async def run():
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            return await asyncio.gather(
                client.get("/items/private-one?token=secret-query", headers={"authorization": "secret-header"}),
                client.get("/items/private-two"),
                client.get("/sync"),
            )

    responses = asyncio.run(run())
    ids = {response.headers["x-request-id"] for response in responses}
    assert len(ids) == 3
    summaries = [item.record for item in records if item.record["extra"].get("event") == "http_request"]
    assert len(summaries) == 3
    assert {item["extra"]["request_id"] for item in summaries} == ids
    assert {item["extra"]["route"] for item in summaries} == {"/items/{item_id}", "/sync"}
    application = [item.record for item in records if item.record["message"].startswith("inside ")]
    assert {item["extra"]["request_id"] for item in application} == ids
    for summary in summaries:
        assert summary["extra"]["status"] == 200
        assert summary["extra"]["completed"] is True
        assert summary["extra"]["duration_ms"] >= 0
        assert "secret" not in str(summary)
        assert "private-" not in str(summary)
    logger.info("outside request")
    assert records[-1].record["extra"].get("request_id", "-") == "-"


def test_stream_is_forwarded_before_producer_finishes(records):
    async def run():
        first_sent = asyncio.Event()
        messages = []

        async def stream():
            yield b"data: first\n\n"
            await asyncio.wait_for(first_sent.wait(), timeout=1)
            yield b"data: last\n\n"

        async def endpoint(scope, receive, send):
            response = StreamingResponse(stream(), media_type="text/event-stream")
            await response(scope, receive, send)

        async def receive():
            return {"type": "http.request", "body": b""}

        async def send(message):
            messages.append(message)
            if message.get("body") == b"data: first\n\n":
                first_sent.set()

        await RequestLoggingMiddleware(endpoint)(
            {"type": "http", "method": "GET", "path": "/stream", "spec_version": "2.4", "asgi": {"spec_version": "2.4"}},
            receive,
            send,
        )
        return messages

    messages = asyncio.run(run())
    assert b"x-request-id" in dict(messages[0]["headers"])
    assert [message.get("body") for message in messages[1:]] == [b"data: first\n\n", b"data: last\n\n", b""]
    summaries = [item.record for item in records if item.record["extra"].get("event") == "http_request"]
    assert len(summaries) == 1
    assert summaries[0]["extra"]["completed"] is True


def test_failed_stream_propagates_and_is_not_logged_as_success(records):
    async def endpoint(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": []})
        raise RuntimeError("stream failed")

    async def receive():
        return {"type": "http.request", "body": b""}

    async def send(message):
        pass

    with pytest.raises(RuntimeError, match="stream failed"):
        asyncio.run(RequestLoggingMiddleware(endpoint)({"type": "http", "method": "GET"}, receive, send))
    summary = next(item.record for item in records if item.record["message"].startswith("HTTP "))
    assert summary["level"].name == "ERROR"
    assert summary["extra"]["status"] == 200
    assert summary["extra"]["failed"] is True
    assert summary["extra"]["completed"] is False
    assert summary["exception"] is None


def test_access_logs_can_be_disabled_without_removing_request_id(records):
    app = FastAPI()
    app.add_middleware(RequestLoggingMiddleware, access_log=False)

    async def run():
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            return await client.get("/missing")

    response = asyncio.run(run())
    assert response.status_code == 404
    assert response.headers["x-request-id"]
    assert not any(item.record["message"].startswith("HTTP ") for item in records)


def test_http_client_logs_do_not_expose_request_urls(records):
    configure_logging(Settings(log_level="DEBUG"))
    try:
        for name in ("httpx", "httpx2", "httpcore", "httpcore2", "openai"):
            logging.getLogger(name).info("GET https://example.com?token=private")
        assert not records
    finally:
        configure_logging(Settings())


def test_handled_dash_error_is_logged_once_and_keeps_user_feedback(records, monkeypatch):
    from src.layouts.app import handle_callback_error
    from src.layouts.app.common import ERROR_FRAGMENT_ID

    updates = []
    monkeypatch.setattr("src.callbacks.app.errors.set_props", lambda component, props: updates.append((component, props)))
    failure = RuntimeError("callback failed")
    with logger.contextualize(request_id="test-callback-request"):
        handle_callback_error(failure)
    matches = [item.record for item in records if item.record["message"] == "Dash callback failed"]
    assert len(matches) == 1
    assert matches[0]["exception"].value is failure
    assert matches[0]["extra"]["request_id"] == "test-callback-request"
    assert updates[0][0] == ERROR_FRAGMENT_ID
    assert updates[0][1]["children"].type == "error"


@pytest.mark.parametrize("changed", [[], ["button.n_clicks"], ['{"index":"private-value"}.value']])
def test_dash_metadata_logs_only_registered_identifiers_and_preserves_body(records, changed):
    payload = {
        "output": "result.children",
        "changedPropIds": changed,
        "inputs": [{"id": "button", "property": "n_clicks", "value": "secret-input"}],
        "state": [{"id": "secret-state", "property": "data", "value": "secret-value"}],
    }
    raw = json.dumps(payload).encode()
    chunks = [raw[:15], raw[15:]]

    async def endpoint(scope, receive, send):
        received = []
        while True:
            message = await receive()
            received.append(message["body"])
            if not message.get("more_body"):
                break
        assert b"".join(received) == raw
        logger.info("inside callback")
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    async def receive():
        chunk = chunks.pop(0)
        return {"type": "http.request", "body": chunk, "more_body": bool(chunks)}

    async def send(message):
        pass

    callbacks = {"result.children": {"inputs": [{"id": "button", "property": "n_clicks"}]}}
    asyncio.run(
        RequestLoggingMiddleware(endpoint, callbacks=callbacks)(
            {"type": "http", "method": "POST", "path": "/_dash-update-component"}, receive, send
        )
    )
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    metadata = summary["extra"]["dash_callback"]
    assert metadata["output"] == "result.children"
    assert metadata["initial"] is (not changed)
    assert metadata["triggered"] == (["<unrecognized>"] if changed and "private" in changed[0] else changed)
    assert summary["extra"]["response_bytes"] == 2
    assert "result.children <- " in summary["message"]
    assert all("secret" not in str(item.record) and "private-value" not in str(item.record) for item in records)
    logger.info("outside callback")
    assert "dash_callback" not in records[-1].record["extra"]


@pytest.mark.parametrize(
    "raw,reason",
    [
        (b"not-json", "invalid-json"),
        (b"[]", "invalid-envelope"),
        (b'{"output":"unknown-secret"}', "unregistered-callback"),
        (b'{"output":"result.children","changedPropIds":null}', "invalid-triggers"),
        (b"x" * (init_logging.CALLBACK_BODY_LIMIT + 1), "body-limit"),
    ],
)
def test_bad_or_large_callback_envelopes_do_not_break_requests_or_leak_data(records, raw, reason):
    async def endpoint(scope, receive, send):
        assert (await receive())["body"] == raw
        await send({"type": "http.response.start", "status": 400, "headers": []})
        await send({"type": "http.response.body", "body": b""})

    async def receive():
        return {"type": "http.request", "body": raw}

    async def send(message):
        pass

    asyncio.run(
        RequestLoggingMiddleware(endpoint, callbacks={"result.children": {}})(
            {"type": "http", "method": "POST", "path": "/_dash-update-component"}, receive, send
        )
    )
    summary = records[-1].record
    assert summary["extra"]["dash_callback"] == {"metadata": reason}
    assert summary["extra"]["status"] == 400
    assert "unknown-secret" not in str(summary)


def test_fastapi_dash_success_and_handled_errors_have_correlated_metadata(records):
    from dash import Input, Output

    from src import create_app

    app = create_app({"TESTING": True})

    @app.state.dash.callback(Output("logging-test-result", "children"), Input("logging-test-button", "n_clicks"))
    def update(clicks):
        logger.info("test callback running")
        if clicks == 2:
            raise ValueError("test callback failure")
        return "done"

    with TestClient(app) as client:
        for clicks in (1, 2):
            response = client.post(
                "/_dash-update-component",
                json={
                    "output": "logging-test-result.children",
                    "outputs": {"id": "logging-test-result", "property": "children"},
                    "changedPropIds": ["logging-test-button.n_clicks"],
                    "inputs": [{"id": "logging-test-button", "property": "n_clicks", "value": clicks}],
                    "state": [],
                },
            )
            assert response.status_code == 200
            correlated = [
                item.record for item in records if item.record["extra"].get("request_id") == response.headers["x-request-id"]
            ]
            summary = next(item for item in correlated if item["extra"].get("event") == "http_request")
            assert summary["extra"]["dash_callback"]["output"] == "logging-test-result.children"
            assert summary["extra"]["callback_failed"] is (clicks == 2)
            assert summary["level"].name == ("ERROR" if clicks == 2 else "INFO")
            assert any(item["message"] == "test callback running" for item in correlated)
            if clicks == 2:
                assert "callback-error" in summary["message"]
                assert summary["extra"]["dash_callback"]["callback_error"] == "ValueError"
                assert sum(item["exception"] is not None for item in correlated) == 1


def test_no_update_and_fixed_console_columns(records, capsys):
    configure_logging(Settings())
    log_http_response("/_dash-update-component", method="POST", status=204)
    log_http_response("/long/route/template", route="/long/route/template")
    log_http_response("/_dash-layout")
    logger.complete()
    output = capsys.readouterr().err
    lines = output.splitlines()
    assert lines == ['INFO:     - - "GET /long/route/template HTTP/1.1" 200 OK']
    summaries = [item.record for item in records if item.record["extra"].get("event") == "http_request"]
    assert "[no-update]" in summaries[0]["message"]


def test_gzip_callback_metadata_has_an_independent_decompressed_limit():
    callbacks = {"result.children": {}}
    payload = gzip.compress(b'{"output":"result.children","changedPropIds":[]}')
    assert init_logging._callback_metadata(payload, callbacks, "gzip")["output"] == "result.children"
    large = gzip.compress(b"x" * (init_logging.CALLBACK_BODY_LIMIT + 1))
    assert len(large) < 1024
    assert init_logging._callback_metadata(large, callbacks, "gzip") == {"metadata": "body-limit"}
    assert init_logging._callback_metadata(payload[:-1], callbacks, "gzip") == {"metadata": "invalid-compression"}
    assert init_logging._callback_metadata(b"bad", callbacks, "gzip") == {"metadata": "invalid-compression"}
    assert init_logging._callback_metadata(payload, callbacks, "br") == {"metadata": "unsupported-encoding"}


@pytest.mark.parametrize("key,transport", [("streamDownlink", "downlink"), ("streamCancel", "cancel")])
def test_dash_stream_control_logs_do_not_expose_connection_ids(key, transport):
    raw = json.dumps({key: {"from": "private-connection-id"}}).encode()
    assert init_logging._callback_metadata(raw, {}) == {"metadata": "available", "transport": transport}


def test_mcp_and_dash_bootstrap_have_distinct_categories(records):
    log_http_response("/_mcp", route="/_mcp", method="POST")
    log_http_response("/_dash-layout")
    log_http_response("/_dash-dependencies")
    summaries = [item.record for item in records if item.record["extra"].get("event") == "http_request"]
    assert [item["extra"]["request_kind"] for item in summaries] == ["mcp", "bootstrap", "bootstrap"]


@pytest.mark.parametrize("log_level,get_lines,post_lines", [("DEBUG", 2, 1), ("INFO", 0, 1), ("WARNING", 0, 0)])
def test_mcp_get_uses_global_polling_log_policy(tmp_path, capsys, log_level, get_lines, post_lines):
    try:
        configure_logging(Settings(log_dir=tmp_path, log_level=log_level))
        log_http_response("/_mcp", content_type="text/event-stream")
        log_http_response("/_mcp", method="POST", status=202)
        log_http_response("/_mcp", status=404)
        logger.complete()

        output = capsys.readouterr().err
        assert output.count('INFO:     - - "GET /_mcp HTTP/1.1" 200 OK') == get_lines
        assert output.count('INFO:     - - "POST /_mcp HTTP/1.1" 202 Accepted') == post_lines
        assert 'WARNING:  - - "GET /_mcp HTTP/1.1" 404 Not Found' in output

        content = (tmp_path / f"docs-{os.getpid()}.jsonl").read_text(encoding="utf-8")
        entries = [json.loads(line)["record"]["extra"] for line in content.splitlines()]
        get_success_phases = [
            entry["phase"]
            for entry in entries
            if entry.get("target") == "/_mcp" and entry["method"] == "GET" and entry["status"] == 200
        ]
        assert get_success_phases == ([] if log_level == "WARNING" else ["start", "end"])
    finally:
        configure_logging(Settings())


@pytest.mark.parametrize("wildcard", ["ALL", "MATCH", "ALLSMALLER"])
def test_pattern_triggers_are_matched_and_grouped_without_concrete_ids(wildcard):
    from dash import Output

    def show_code():
        pass

    output = "..modal.open...modal.title...code.code.."
    callbacks = {
        output: {
            "inputs": [{"id": json.dumps({"type": "demo-more", "index": [wildcard]}), "property": "n_clicks"}],
            "output": [Output("modal", "open"), Output("modal", "title"), Output("code", "code")],
            "callback": show_code,
        }
    }
    changes = [json.dumps({"index": f"private-{index}", "type": "demo-more"}) + ".n_clicks" for index in range(32)]
    metadata = init_logging._callback_metadata(json.dumps({"output": output, "changedPropIds": changes}).encode(), callbacks)
    label = f"demo-more[index={wildcard}].n_clicks"
    assert metadata["triggered"] == [label]
    assert metadata["trigger_counts"] == {label: 32}
    assert metadata["trigger_count"] == 32
    assert metadata["outputs"] == ["modal.open", "modal.title", "code.code"]
    target, trigger = init_logging._callback_summary(metadata)
    assert target.endswith("show_code [out=3]")
    assert trigger == f"{label} x32"
    assert "private-" not in str(metadata)


def test_pattern_matching_respects_constants_properties_and_partial_patterns():
    inputs: list[dict] = [{"id": '{"type":"item","index":["ALL"]}', "property": "value"}]
    assert init_logging._callback_triggers(['{"type":"other","index":"secret"}.value'], inputs)["triggered"] == ["<unrecognized>"]
    assert init_logging._callback_triggers(['{"type":"item","index":"secret"}.other'], inputs)["triggered"] == ["<unrecognized>"]
    extended = '{"type":"item","index":"secret","extra":"private"}.value'
    assert init_logging._callback_triggers([extended], inputs)["triggered"] == ["<unrecognized>"]
    inputs[0]["partial"] = True
    assert init_logging._callback_triggers([extended], inputs)["triggered"] == ["item[index=ALL].value"]
    assert init_logging._callback_triggers(["{bad-json}.value"], inputs)["triggered"] == ["<unrecognized>"]


def test_docs_code_viewer_callback_has_a_compact_registered_summary():
    from src import create_app

    app = create_app({"TESTING": True}).state.dash
    output = next(key for key in app.callback_map if "demo-code-modal.open" in key)
    changes = [json.dumps({"type": "demo-more", "index": f"demo-{index}"}) + ".n_clicks" for index in range(40)]
    metadata = init_logging._callback_metadata(
        json.dumps({"output": output, "changedPropIds": changes}).encode(), app.callback_map
    )
    target, trigger = init_logging._callback_summary(metadata)
    assert target == "app.code_viewer.show_code [out=5]"
    assert trigger == "demo-more[index=ALL].n_clicks x40"
    assert len(metadata["outputs"]) == 5
    assert "demo-code-highlight.code" in metadata["outputs"]
    assert "demo-39" not in str(metadata)


def test_callable_callback_metadata_does_not_require_a_function_qualname():
    from functools import partial

    callback = partial(str, encoding="utf-8")
    metadata = init_logging._callback_metadata(
        b'{"output":"result.children","changedPropIds":[]}', {"result.children": {"callback": callback}}
    )
    assert metadata["function"] == "functools.partial"
    assert metadata["initial"] is True


@pytest.mark.parametrize("verbose", [False, True])
def test_successful_initial_callbacks_are_console_only_debug_but_remain_in_json(tmp_path, capsys, verbose):
    from starlette.requests import Request

    app = FastAPI()
    app.add_middleware(RequestLoggingMiddleware, callbacks={"result.children": {"inputs": []}})

    @app.post("/_dash-update-component")
    async def callback(request: Request):
        await request.json()
        return {"response": {}}

    try:
        configure_logging(Settings(log_dir=tmp_path, log_level="DEBUG" if verbose else "INFO"))
        with TestClient(app) as client:
            response = client.post("/_dash-update-component", json={"output": "result.children", "changedPropIds": []})
        logger.complete()
        console = capsys.readouterr().err
        assert ('"POST /_dash-update-component HTTP/1.1" 200 OK' in console) is verbose
        records = [json.loads(line)["record"] for line in (tmp_path / f"docs-{os.getpid()}.jsonl").read_text().splitlines()]
        summary = next(item for item in records if item["extra"].get("event") == "http_request")
        assert summary["extra"]["request_id"] == response.headers["x-request-id"]
        assert summary["level"]["name"] == "INFO"
        assert summary["extra"]["dash_callback"]["initial"] is True
    finally:
        configure_logging(Settings())


@pytest.mark.parametrize("level,slow,completed", [("WARNING", True, True), ("ERROR", False, True), ("WARNING", False, False)])
def test_initial_callback_problems_are_never_hidden(level, slow, completed):
    record = {
        "level": logger.level(level),
        "extra": {
            "event": "http_request",
            "request_kind": "callback",
            "dash_callback": {"initial": True},
            "slow": slow,
            "completed": completed,
        },
    }
    assert init_logging._console_record_visible(record, verbose=False)


@pytest.mark.parametrize("prefix", ["", "/docs"])
@pytest.mark.parametrize(
    "kind,key,suffix",
    [
        ("overview", None, ""),
        ("component", "form", "/components/form"),
        ("example", "form-basic", "/examples/form-basic"),
    ],
)
def test_callback_route_store_recovers_the_canonical_page(prefix, kind, key, suffix):
    pages = frozenset({prefix or "/", prefix + "/components/form", prefix + "/examples/form-basic"})
    callback = {"inputs": [{"id": "route", "property": "data"}]}
    payload = {
        "output": "result.children",
        "changedPropIds": ["route.data"],
        "inputs": [{"id": "route", "property": "data", "value": {"kind": kind, "key": key, "secret": "private-input"}}],
    }
    metadata = init_logging._callback_metadata(
        json.dumps(payload).encode(), {"result.children": callback}, pages=pages, prefix=prefix
    )
    assert metadata["page_path"] == (prefix + suffix or "/")
    assert metadata["page_source"] == "route"
    assert "private-input" not in str(metadata)


def test_location_pathname_is_logged_only_when_declared_and_allowlisted():
    pages = frozenset({"/components/form"})
    callback = {"inputs": [{"id": "location", "property": "pathname"}]}
    for value, expected in [
        ("/components/form/", "/components/form"),
        ("/private-path", None),
        ("/components/form?secret=token", None),
    ]:
        payload = {"inputs": [{"id": "location", "property": "pathname", "value": value}]}
        context = init_logging._callback_page(payload, callback, pages, "")
        assert context.get("page_path") == expected
        assert init_logging._callback_page(payload, {}, pages, "") == {}


@pytest.mark.parametrize("value", [{"kind": []}, {"kind": {}}, {"kind": "component", "key": []}, None])
def test_malformed_route_context_does_not_break_callback_logging(value):
    payload = {"inputs": [{"id": "route", "property": "data", "value": value}]}
    assert (
        init_logging._callback_page(
            payload, {"inputs": [{"id": "route", "property": "data"}]}, frozenset({"/components/form"}), ""
        )
        == {}
    )


@pytest.mark.parametrize(
    "referrer,expected",
    [
        ("http://test/components/form?token=private#secret", "/components/form"),
        ("http://external/components/form", None),
        ("https://test/components/form", None),
        ("http://test/private-path", None),
        ("http://[broken", None),
    ],
)
def test_callback_referrer_is_same_origin_allowlisted_and_query_free(referrer, expected):
    async def app(scope, receive, send):
        pass

    middleware = RequestLoggingMiddleware(app, page_paths=frozenset({"/components/form"}))
    context = middleware._referrer_page(
        {
            "type": "http",
            "scheme": "http",
            "headers": [
                (b"host", b"test"),
                (b"referer", referrer.encode()),
            ],
        }
    )
    assert context.get("page_path") == expected
    assert "private" not in str(context)
    assert "secret" not in str(context)


def test_callback_pages_are_isolated_and_current_route_overrides_old_referrer(records, capsys):
    from starlette.requests import Request

    configure_logging(Settings())
    app = FastAPI()
    app.add_middleware(
        RequestLoggingMiddleware,
        page_paths=frozenset({"/components/form", "/components/button"}),
        callbacks={"result.children": {"inputs": [{"id": "route", "property": "data"}]}},
    )

    @app.post("/_dash-update-component")
    async def callback(request: Request):
        await request.json()
        await asyncio.sleep(0)
        return {"response": {}}

    async def run():
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            return await asyncio.gather(
                *[
                    client.post(
                        "/_dash-update-component",
                        headers={"referer": "http://test/components/button?token=private"},
                        json={
                            "output": "result.children",
                            "changedPropIds": ["route.data"],
                            "inputs": [{"id": "route", "property": "data", "value": {"kind": "component", "key": key}}],
                        },
                    )
                    for key in ("form", "button")
                ]
            )

    responses = asyncio.run(run())
    summaries = [item.record for item in records if item.record["extra"].get("event") == "http_request"]
    by_request = {item["extra"]["request_id"]: item for item in summaries}
    for response, page in zip(responses, ("form", "button"), strict=True):
        record = by_request[response.headers["x-request-id"]]
        assert record["extra"]["page_path"] == f"/components/{page}"
        assert record["extra"]["page_source"] == "route"
        assert record["extra"]["target"] == "/_dash-update-component"
        assert f"page=/components/{page} | cb=result.children" in record["message"]
        assert "private" not in str(record)
    logger.complete()
    assert capsys.readouterr().err == ""


def test_credentials_are_redacted_from_terminal_json_and_exception_chains(tmp_path, capsys):
    try:
        configure_logging(Settings(log_dir=tmp_path))
        logger.bind(api_key="structured-private", nested={"password": "nested-private"}).info(
            "GET https://name:url-private@example.test/?token=query-private Authorization: Bearer bearer-private"
        )
        try:
            try:
                raise ValueError("password=cause-private")
            except ValueError as error:
                raise RuntimeError("api_key=exception-private") from error
        except RuntimeError:
            logger.exception("request failed token=message-private")
        logger.complete()
        terminal = capsys.readouterr().err
        raw = (tmp_path / f"docs-{os.getpid()}.jsonl").read_text()
        for secret in (
            "structured-private",
            "nested-private",
            "url-private",
            "query-private",
            "bearer-private",
            "cause-private",
            "exception-private",
            "message-private",
        ):
            assert secret not in terminal
            assert secret not in raw
        items = [json.loads(line) for line in raw.splitlines()]
        assert items[0]["record"]["extra"]["api_key"] == "[REDACTED]"
        assert items[1]["record"]["exception"]["type"] == "RuntimeError"
        assert "ValueError" in items[1]["text"]
        assert "RuntimeError" in terminal
        assert "test_credentials_are_redacted" in terminal
    finally:
        configure_logging(Settings())


def test_password_only_redis_urls_and_large_messages_are_safe():
    from src.extensions.log_redaction import redact_text

    assert "private" not in redact_text("redis://:private@localhost/0")
    assert redact_text("x" * 260000) == "x" * 260000
    assert redact_text("GET /examples/button-basic HTTP/1.1") == "GET /examples/button-basic HTTP/1.1"
    assert redact_text("GET /bearer HTTP/1.1") == "GET /bearer HTTP/1.1"


def test_split_json_files_route_each_record_once(tmp_path):
    try:
        configure_logging(Settings(log_dir=tmp_path, log_split_files=True))
        logger.info("application event")
        log_http_response("/test")
        logger.error("application failure")
        logger.complete()
        groups = {
            channel: [
                json.loads(line)["record"] for line in (tmp_path / f"docs-{channel}-{os.getpid()}.jsonl").read_text().splitlines()
            ]
            for channel in ("access", "app", "error")
        }
        assert len(groups["access"]) == len(groups["app"]) == len(groups["error"]) == 1
        assert groups["access"][0]["extra"]["event"] == "http_request"
        assert groups["app"][0]["message"] == "application event"
        assert groups["error"][0]["message"] == "application failure"
    finally:
        configure_logging(Settings())


@pytest.mark.parametrize(
    "path,kind,details,expected",
    [
        ("/components/form", "page", {}, ("page", 2000)),
        ("/_dash-update-component", "callback", {}, ("callback", 500)),
        ("/_dash-update-component", "callback", {"function": "app.routing.render_route"}, ("page", 2000)),
        ("/api/event-source-post", "request", {}, ("api", 10000)),
        ("/_reload-hash", "poll", {}, ("poll", 1000)),
    ],
)
def test_slow_thresholds_follow_request_workload(path, kind, details, expected):
    middleware = RequestLoggingMiddleware(FastAPI(), slow_thresholds={"page": 2000, "callback": 500, "api": 10000})
    assert middleware._slow_policy({"type": "http", "path": path}, kind, details) == expected


def test_metadata_summary_is_periodic_bounded_and_flushes_remaining_counts(records, monkeypatch):
    now = [0.0]
    monkeypatch.setattr(init_logging, "monotonic", lambda: now[0])
    middleware = RequestLoggingMiddleware(FastAPI(), metadata_summary_seconds=60)
    for _ in range(25):
        middleware._count_metadata({"metadata": "body-limit"})
    assert not [item for item in records if item.record["extra"].get("event") == "callback_metadata_summary"]
    now[0] = 61
    middleware._count_metadata({"metadata": "invalid-json"})
    summaries = [item.record for item in records if item.record["extra"].get("event") == "callback_metadata_summary"]
    assert summaries[-1]["extra"]["counts"] == {"body-limit": 25, "invalid-json": 1}
    middleware._count_metadata({"metadata": "invalid-envelope"})
    middleware.flush_metadata_summary()
    assert records[-1].record["extra"]["counts"] == {"invalid-envelope": 1}
    middleware.flush_metadata_summary()
    assert len([item for item in records if item.record["extra"].get("event") == "callback_metadata_summary"]) == 2


def test_stream_start_is_logged_before_the_first_body(records, capsys):
    configure_logging(Settings())

    async def endpoint(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", b"text/event-stream")]})
        starts = [item.record for item in records if item.record["extra"].get("event") == "http_stream_start"]
        assert len(starts) == 1
        assert starts[0]["extra"]["first_response_ms"] >= 0
        logger.complete()
        assert capsys.readouterr().err == 'INFO:     - - "GET /api/stream HTTP/1.1" 200 OK\n'
        await send({"type": "http.response.body", "body": b"data: ready\n\n"})

    async def receive():
        raise AssertionError("stream logger must not read input")

    async def send(message):
        pass

    scope = {"type": "http", "method": "GET", "path": "/api/stream", "route": SimpleNamespace(path="/api/stream")}
    asyncio.run(RequestLoggingMiddleware(endpoint)(scope, receive, send))
    events = [item.record for item in records if item.record["extra"].get("event") in {"http_stream_start", "http_request"}]
    assert len(events) == 2
    assert events[0]["extra"]["request_id"] == events[1]["extra"]["request_id"]


@pytest.mark.parametrize("failed", [False, True])
def test_incomplete_streams_keep_http_formatted_warning_or_error(records, capsys, failed):
    configure_logging(Settings())

    async def endpoint(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", b"text/event-stream")]})
        if failed:
            raise RuntimeError("stream failed")

    async def receive():
        raise AssertionError("stream logger must not read input")

    async def send(message):
        pass

    scope = {
        "type": "http",
        "method": "POST",
        "path": "/api/stream",
        "http_version": "1.1",
        "client": ("127.0.0.1", 8051),
        "route": SimpleNamespace(path="/api/stream"),
    }
    request = RequestLoggingMiddleware(endpoint)(scope, receive, send)
    if failed:
        with pytest.raises(RuntimeError, match="stream failed"):
            asyncio.run(request)
    else:
        asyncio.run(request)
    logger.complete()
    level = "ERROR:    " if failed else "WARNING:  "
    line = '127.0.0.1:8051 - "POST /api/stream HTTP/1.1" 200 OK\n'
    assert capsys.readouterr().err == f"INFO:     {line}{level}{line}"
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    assert summary["extra"]["completed"] is False
    assert summary["extra"]["failed"] is failed


def test_verbose_stream_logs_keep_both_phases_in_http_format(records, capsys):
    try:
        configure_logging(Settings(log_level="DEBUG"))
        log_http_response("/api/stream", method="POST", content_type="text/event-stream")
        logger.complete()
        lines = capsys.readouterr().err.splitlines()
        access = [line for line in lines if '"POST /api/stream HTTP/1.1"' in line]
        assert access == ['INFO:     - - "POST /api/stream HTTP/1.1" 200 OK'] * 2
        assert "Stream opened" not in "\n".join(lines)
    finally:
        configure_logging(Settings())


def test_workload_thresholds_control_severity_and_are_recorded(records, monkeypatch):
    times = iter([0.0, 0.75, 0.0, 0.75])
    monkeypatch.setattr(init_logging, "perf_counter", lambda: next(times))
    log_http_response("/_dash-update-component", method="POST", slow_thresholds={"callback": 500})
    log_http_response("/api/work", slow_thresholds={"api": 10000})
    summaries = [item.record for item in records if item.record["extra"].get("event") == "http_request"]
    assert [item["level"].name for item in summaries] == ["WARNING", "INFO"]
    assert [item["extra"]["slow_threshold_ms"] for item in summaries] == [500, 10000]


def test_new_logging_configuration_uses_documented_env_names(monkeypatch):
    monkeypatch.setenv("LOG_SPLIT_FILES", "true")
    monkeypatch.setenv("ACCESS_LOG_PAGE_SLOW_MS", "1500")
    monkeypatch.setenv("ACCESS_LOG_CALLBACK_SLOW_MS", "300")
    monkeypatch.setenv("ACCESS_LOG_API_SLOW_MS", "8000")
    monkeypatch.setenv("ACCESS_LOG_METADATA_SUMMARY_SECONDS", "30")
    settings = load_settings()
    assert settings.log_split_files
    assert (settings.access_log_page_slow_ms, settings.access_log_callback_slow_ms, settings.access_log_api_slow_ms) == (
        1500,
        300,
        8000,
    )
    assert settings.access_log_metadata_summary_seconds == 30
    with pytest.raises(ValueError):
        Settings.model_validate({"access_log_callback_slow_ms": 0})


def test_settings_have_no_prefixed_environment_aliases():
    assert all(field.validation_alias is None for field in Settings.model_fields.values())
    assert Settings.model_config.get("env_prefix", "") == ""


def test_unprefixed_settings_load_from_local_env_files(tmp_path, monkeypatch):
    for name in ("LOG_LEVEL", "ACCESS_LOG", "DEV_TOOLS"):
        monkeypatch.delenv(name, raising=False)
    dotenv = tmp_path / ".env.local"
    dotenv.write_text("LOG_LEVEL=ERROR\nACCESS_LOG=false\nDEV_TOOLS=true\n", encoding="utf-8")

    class LocalSettings(Settings):
        model_config = Settings.model_config.copy()
        model_config["env_file"] = dotenv

    settings = LocalSettings()
    assert settings.log_level == "ERROR"
    assert settings.access_log is False
    assert settings.dev_tools is True


def test_uvicorn_style_access_uses_asgi_peer_not_untrusted_forwarded_headers(records, capsys):
    configure_logging(Settings())
    app = FastAPI()
    app.add_middleware(RequestLoggingMiddleware)

    @app.get("/api/test")
    async def endpoint():
        return {"ok": True}

    async def run():
        transport = ASGITransport(app=app, client=("127.0.0.1", 4321))
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.get("/api/test?token=secret", headers={"x-forwarded-for": "203.0.113.99"})

    response = asyncio.run(run())
    logger.complete()
    assert capsys.readouterr().err == 'INFO:     127.0.0.1:4321 - "GET /api/test HTTP/1.1" 200 OK\n'
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    assert summary["extra"]["client_addr"] == "127.0.0.1:4321"
    assert summary["extra"]["request_id"] == response.headers["x-request-id"]
    assert summary["extra"]["duration_ms"] >= 0
    assert "secret" not in str(summary)


def test_navigation_logs_only_successful_page_changes_and_not_locale_renders(records, monkeypatch, capsys):
    from dash import html
    from src.callbacks.app import routing

    from src import create_app

    monkeypatch.setattr(routing, "render_document", lambda *args: html.Div("page"))
    app = create_app({"TESTING": True})
    callback_id = next(key for key in app.state.dash.callback_map if "content.data-rendered-locale" in key)

    def navigate(client, key, locale, ready, rendered_locale):
        return client.post(
            "/_dash-update-component",
            json={
                "output": callback_id,
                "outputs": [
                    {"id": "content", "property": prop} for prop in ("children", "data-route-ready", "data-rendered-locale")
                ],
                "inputs": [
                    {"id": "route", "property": "data", "value": {"kind": "component", "key": key}},
                    {"id": "locale", "property": "data", "value": locale},
                ],
                "state": [
                    {"id": "content", "property": "data-route-ready", "value": ready},
                    {"id": "content", "property": "data-rendered-locale", "value": rendered_locale},
                ],
                "changedPropIds": ["route.data" if key != ready else "locale.data"],
            },
        )

    with TestClient(app) as client:
        for args in (
            ("form", "zh-cn", "overview", "zh-cn"),
            ("form", "en-us", "form", "zh-cn"),
            ("form", "en-us", "form", "en-us"),
            ("button", "en-us", "form", "en-us"),
            ("button", "en-us", "overview", "en-us"),
        ):
            assert navigate(client, *args).status_code in {200, 204}
    navigation = [item.record for item in records if item.record["extra"].get("event") == "page_navigation"]
    assert [item["extra"]["page_path"] for item in navigation] == ["/components/form", "/components/button", "/components/button"]
    assert all(item["extra"]["request_id"] for item in navigation)
    assert all(item["extra"]["client_addr"] == "testclient:50000" for item in navigation)
    logger.complete()
    console = capsys.readouterr().err
    assert console.count('INFO:     testclient:50000 - "GET /components/form HTTP/1.1" 200 OK') == 1
    assert console.count('INFO:     testclient:50000 - "GET /components/button HTTP/1.1" 200 OK') == 2
    assert all(item["extra"]["logical_request"] is True for item in navigation)
    assert all(item["extra"]["transport_method"] == "POST" for item in navigation)
    assert all(item["extra"]["transport_status"] == 200 for item in navigation)
    assert "/_dash-update-component" not in console


@pytest.mark.parametrize(
    "kind,key,initial_path,broken,logical_status",
    [
        ("component", "form", "/components/form", False, 200),
        ("not-found", None, None, False, 404),
        ("component", "form", "/components/form", True, 500),
    ],
)
def test_logical_page_status_and_first_document_deduplication(
    records, monkeypatch, capsys, kind, key, initial_path, broken, logical_status
):
    from dash import html
    from src.callbacks.app import routing

    from src import create_app

    def render(*args):
        if broken:
            raise RuntimeError("render failed")
        return html.Div("page")

    monkeypatch.setattr(routing, "render_document", render)
    app = create_app({"TESTING": True})
    callback_id = next(key for key in app.state.dash.callback_map if "content.data-rendered-locale" in key)
    route = {"kind": kind, "key": key, "initial_path": initial_path}
    with TestClient(app) as client:
        if logical_status == 200:
            assert client.get("/components/form").status_code == 200
        response = client.post(
            "/_dash-update-component",
            json={
                "output": callback_id,
                "outputs": [
                    {"id": "content", "property": prop} for prop in ("children", "data-route-ready", "data-rendered-locale")
                ],
                "inputs": [
                    {"id": "route", "property": "data", "value": route},
                    {"id": "locale", "property": "data", "value": "zh-cn"},
                ],
                "state": [
                    {"id": "content", "property": "data-route-ready", "value": "false"},
                    {"id": "content", "property": "data-rendered-locale", "value": "zh-cn"},
                ],
                "changedPropIds": ["route.data"],
            },
        )
    assert response.status_code == 200
    logical = [item.record for item in records if item.record["extra"].get("event") == "page_navigation"]
    assert len(logical) == 1
    extra = logical[0]["extra"]
    assert extra["status"] == logical_status
    assert extra["logical_request"] is True
    assert extra["method"] == "GET"
    assert extra["transport_target"] == "/_dash-update-component"
    assert extra["transport_status"] == 200
    logger.complete()
    console = capsys.readouterr().err
    if logical_status == 200:
        assert console.count('"GET /components/form HTTP/1.1" 200 OK') == 1
        assert extra["console_duplicate"] is True
    elif logical_status == 404:
        assert '"GET <not-found> HTTP/1.1" 404 Not Found' in console
    else:
        assert '"GET /components/form HTTP/1.1" 500 Internal Server Error' in console
        errors = [item.record for item in records if item.record["extra"].get("event") == "dash_callback_error"]
        assert len(errors) == 1 and errors[0]["exception"] is not None


def test_real_and_logical_missing_pages_include_the_requested_path(records, capsys):
    from src import create_app

    app = create_app({"TESTING": True})
    callback_id = next(key for key in app.state.dash.callback_map if "content.data-rendered-locale" in key)
    with TestClient(app) as client:
        assert client.get("/missing-document?token=private").status_code == 404
        for index, (pathname, ready, locale) in enumerate(
            (
                ("/missing-document", "overview", "zh-cn"),
                ("/missing-document", "not-found:/missing-document", "en-us"),
                ("/missing", "not-found:/missing-document", "en-us"),
            )
        ):
            route = {"kind": "not-found", "key": None, "pathname": pathname}
            if index == 0:
                route["initial_path"] = pathname
            response = client.post(
                "/_dash-update-component",
                json={
                    "output": callback_id,
                    "outputs": [
                        {"id": "content", "property": prop} for prop in ("children", "data-route-ready", "data-rendered-locale")
                    ],
                    "inputs": [
                        {"id": "route", "property": "data", "value": route},
                        {"id": "locale", "property": "data", "value": locale},
                    ],
                    "state": [
                        {"id": "content", "property": "data-route-ready", "value": ready},
                        {"id": "content", "property": "data-rendered-locale", "value": "zh-cn"},
                    ],
                    "changedPropIds": ["route.data"],
                },
            )
            assert response.status_code == 200
    logger.complete()
    console = capsys.readouterr().err
    assert '"GET /missing-document HTTP/1.1" 200 OK' not in console
    assert console.count('"GET /missing-document HTTP/1.1" 404 Not Found') == 1
    assert console.count('"GET /missing HTTP/1.1" 404 Not Found') == 1
    assert "<page>" not in console and "<not-found>" not in console
    assert "private" not in console
    logical = [item.record for item in records if item.record["extra"].get("event") == "page_navigation"]
    assert [item["extra"]["page_path"] for item in logical] == ["/missing-document", "/missing"]
    assert all(item["extra"]["status"] == 404 for item in logical)
