"""Logging configuration, request isolation and streaming contracts."""

import asyncio
import gzip
import io
import json
import logging
import os
import re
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
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} \| WARNING  \| one application warning\n", output)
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
    monkeypatch.setenv("DOCS_LOG_DIR", "logs")
    monkeypatch.setenv("DOCS_LOG_ROTATION_MB", "25")
    monkeypatch.setenv("DOCS_LOG_RETENTION_DAYS", "7")
    monkeypatch.setenv("DOCS_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("DOCS_ACCESS_LOG", "false")
    monkeypatch.setenv("DOCS_ACCESS_LOG_SLOW_MS", "250")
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
        assert "HTTP GET     200" in output
        assert "| poll     | request=" in output
        assert "| /_reload-hash" in output
        assert re.search(r"200\s+\d+\.\d ms", output)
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
    assert f" | {level:<8} | HTTP GET     {status}" in output
    assert "| /assets/*" in output
    assert "request=" in output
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
    assert " | WARNING  | HTTP GET     200" in output
    assert "125.0 ms | poll" in output
    assert "| /_reload-hash [slow]" in output
    assert summary["extra"]["slow"] is True
    assert summary["extra"]["duration_ms"] == 125.0


def test_incomplete_poll_is_visible_on_console(records, capsys):
    configure_logging(Settings())
    log_http_response("/_reload-hash", complete=False)
    logger.complete()
    output = capsys.readouterr().err
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    assert summary["level"].name == "WARNING"
    assert "[incomplete]" in output
    assert summary["extra"]["completed"] is False


def test_normal_dash_callbacks_remain_visible_on_console(records, capsys):
    configure_logging(Settings())
    log_http_response("/_dash-update-component", method="POST")
    logger.complete()
    output = capsys.readouterr().err
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    assert "HTTP POST    200" in output
    assert "| callback | request=" in output
    assert "| /_dash-update-component" in output
    assert summary["extra"]["request_kind"] == "callback"
    assert summary["level"].name == "INFO"


@pytest.mark.parametrize("content_type", ["text/event-stream; charset=utf-8", "application/x-ndjson"])
def test_stream_lifetime_is_not_reported_as_a_slow_request(records, capsys, monkeypatch, content_type):
    configure_logging(Settings())
    times = iter([0.0, 2.0])
    monkeypatch.setattr(init_logging, "perf_counter", lambda: next(times))
    log_http_response("/api/stream", content_type=content_type)
    logger.complete()
    output = capsys.readouterr().err
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    assert "2000.0 ms" in output
    assert summary["level"].name == "INFO"
    assert summary["extra"]["streaming"] is True
    assert summary["extra"]["duration_ms"] == 2000.0
    assert summary["extra"]["slow"] is False


@pytest.mark.parametrize(
    "path,route,prefix,expected",
    [
        ("/", "{path:path}", "/", "/"),
        ("/components/button", "{path:path}", "/", "/components/button"),
        ("/private-page", "{path:path}", "/", "<page>"),
        ("/items/private-item", "/items/{item_id}", "/", "/items/{item_id}"),
        ("/docs/components/button", "/docs/{path:path}", "/docs/", "/docs/components/button"),
    ],
)
def test_access_targets_use_only_public_paths_or_route_templates(records, path, route, prefix, expected):
    log_http_response(
        path,
        route=route,
        route_prefix=prefix,
        page_paths=frozenset({"/components/button", "/docs/components/button"}),
    )
    summary = next(item.record for item in records if item.record["extra"].get("event") == "http_request")
    assert summary["extra"]["target"] == expected
    assert "private-" not in str(summary)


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
            assert "\x1b[36mcolored message\x1b[0m" in output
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
        assert " | INFO     | structured request | request=file-req\n" in console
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
        assert " | INFO     | Dash internal info\n" in output
    finally:
        configure_logging(Settings())


def test_app_lifecycle_and_requests_reach_json_files(tmp_path):
    from src import create_app

    try:
        app = create_app({"LOG_DIR": tmp_path, "REDIS_URL": None, "BACKEND_API_URL": None})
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
    summaries = [item.record for item in records if item.record["message"].startswith("HTTP ")]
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
    summaries = [item.record for item in records if item.record["message"].startswith("HTTP ")]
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
    matches = [item.record for item in records if item.record["message"] == "Unhandled Dash callback error"]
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
    assert metadata["triggered"] == (["<pattern-or-unrecognized>"] if changed and "private" in changed[0] else changed)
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
    assert len(lines) == 3
    assert len({line.index(" ms | ") for line in lines}) == 1
    assert len({line.index("request=") for line in lines}) == 1
    assert "[no-update]" in lines[0]
    assert all(re.search(r"request=[0-9a-f]{8}", line) for line in lines)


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
