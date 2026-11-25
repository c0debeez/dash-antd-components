"""Exercise real reload workers: mocked lifespan alone cannot expose queue leaks."""

import json
import os
import signal
import socket
import subprocess
import sys
import threading
from pathlib import Path

import httpx
import pytest
from loguru import logger
from src.config import Settings
from src.extensions import init_logging
from websockets.sync.client import connect


def test_finish_logging_is_idempotent_and_preserves_external_sinks():
    messages = []
    external_sink = logger.add(messages.append)
    settings = Settings(testing=True)
    try:
        init_logging.configure_logging(settings)
        queued_sinks = init_logging._sink_ids.copy()
        init_logging.finish_logging(settings)
        synchronous_sinks = init_logging._sink_ids.copy()
        assert queued_sinks != synchronous_sinks
        init_logging.finish_logging(settings)
        assert init_logging._sink_ids == synchronous_sinks
        logger.info("Final server message")
        assert messages[-1].record["message"] == "Final server message"
        # A later application lifespan must restore queued logging.
        init_logging.configure_logging(settings)
        assert init_logging._sink_ids != synchronous_sinks
    finally:
        logger.remove(external_sink)
        init_logging.configure_logging(Settings())


@pytest.mark.skipif(os.name != "posix", reason="POSIX Ctrl+C process-group delivery")
@pytest.mark.parametrize("json_logs", [False, True, "split"], ids=["console", "console-and-json", "split-json"])
def test_ctrl_c_releases_logging_queues_in_reload_workers(tmp_path, json_logs):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    command = (
        "import runpy, uvicorn; run = uvicorn.run; "
        f"uvicorn.run = lambda *args, **kwargs: run(*args, **{{**kwargs, 'port': {port}}}); "
        "runpy.run_path('app.py', run_name='__main__')"
    )
    environment = os.environ.copy()
    environment.pop("LOG_DIR", None)
    environment["DEV_TOOLS"] = "true"
    environment["LOG_SPLIT_FILES"] = "true" if json_logs == "split" else "false"
    environment["TESTING"] = "false" if json_logs else "true"
    if json_logs:
        environment["LOG_DIR"] = str(tmp_path)
    process = subprocess.Popen(  # noqa: S603 - repository-owned application on an ephemeral port.
        [sys.executable, "-u", "-c", command],
        cwd=Path(__file__).resolve().parents[1],
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
    )
    started = threading.Event()
    output = []

    def read_output():
        assert process.stdout is not None
        for line in process.stdout:
            output.append(line)
            if "Application startup complete." in line:
                started.set()

    reader = threading.Thread(target=read_output, daemon=True)
    reader.start()
    try:
        assert started.wait(40), "".join(output)
        response = httpx.get(f"http://127.0.0.1:{port}/", trust_env=False)
        assert response.status_code == 200
        assert '"ui":true' in response.text
        assert "DashDevtoolsPlus" in response.text
        with connect(f"ws://127.0.0.1:{port}/socket.io/?EIO=4&transport=websocket", proxy=None) as connection:
            assert str(connection.recv()).startswith("0{")
        os.killpg(process.pid, signal.SIGINT)
        process.wait(timeout=20)
        reader.join(timeout=10)
        assert not reader.is_alive(), "Server subprocesses did not close their output streams"
        captured = "".join(output)
        assert process.returncode == 0, captured
        assert "Documentation application stopped" in captured
        assert "Stopping reloader process" in captured
        assert captured.count("MCP routes registered at") == 1
        assert "resource_tracker" not in captured
        assert "Traceback" not in captured
        assert captured.count('"GET / HTTP/1.1"') == 1
        if json_logs:
            records = [json.loads(line)["record"] for path in tmp_path.glob("*.jsonl") for line in path.read_text().splitlines()]
            assert any(record["message"] == "Documentation application stopped" for record in records)
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=10)
        reader.join(timeout=10)
        if process.stdout is not None:
            process.stdout.close()
