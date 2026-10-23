"""Logging configuration, request isolation and streaming contracts."""

import asyncio
import json
import logging

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from loguru import logger
from src.config import Settings, load_settings
from src.extensions import init_logging
from src.extensions.init_logging import InterceptHandler, RequestLoggingMiddleware, configure_logging
from starlette.responses import StreamingResponse


@pytest.fixture
def records():
    messages = []
    sink = logger.add(messages.append, diagnose=False, backtrace=False)
    try:
        yield messages
    finally:
        logger.remove(sink)


def test_configuration_is_idempotent_and_keeps_external_sinks(records, capsys):
    settings = Settings(log_format="json", log_level="WARNING")
    try:
        configure_logging(settings)
        first_sink = init_logging._sink_id
        configure_logging(settings)
        assert init_logging._sink_id == first_sink
        assert sum(isinstance(handler, InterceptHandler) for handler in logging.getLogger().handlers) == 1
        logger.warning("one application warning")
        logger.info("hidden below configured level")
        logger.complete()
        output = [json.loads(line) for line in capsys.readouterr().err.splitlines()]
        assert [item["record"]["message"] for item in output] == ["one application warning"]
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
    monkeypatch.setenv("DOCS_LOG_FORMAT", "json")
    monkeypatch.setenv("DOCS_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("DOCS_ACCESS_LOG", "false")
    settings = load_settings()
    assert (settings.log_format, settings.log_level, settings.access_log) == ("json", "DEBUG", False)
    with pytest.raises(ValueError):
        Settings.model_validate({"log_format": "invalid"})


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
