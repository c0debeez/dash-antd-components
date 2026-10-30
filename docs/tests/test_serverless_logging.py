"""Logging must not prevent a serverless worker from importing the application."""

import json
import multiprocessing
import os
import subprocess
import sys

import pytest
from loguru import logger
from src.config import DOCS_ROOT, Settings
from src.extensions import init_logging
from src.extensions.init_logging import configure_logging, finish_logging


@pytest.mark.parametrize("platform", ["VERCEL", "AWS_LAMBDA_FUNCTION_NAME"])
@pytest.mark.parametrize("files", ["none", "combined", "split"])
def test_serverless_sinks_do_not_create_multiprocessing_queues(monkeypatch, tmp_path, capsys, platform, files):
    monkeypatch.delenv("VERCEL", raising=False)
    monkeypatch.delenv("AWS_LAMBDA_FUNCTION_NAME", raising=False)
    monkeypatch.setenv(platform, "1" if platform == "VERCEL" else "test-function")

    def unavailable_queue(*args, **kwargs):
        raise FileNotFoundError("POSIX semaphores are unavailable")

    monkeypatch.setattr(multiprocessing, "SimpleQueue", unavailable_queue)
    settings = Settings(log_dir=tmp_path if files != "none" else None, log_split_files=files == "split", testing=False)
    try:
        configure_logging(settings)
        sinks = init_logging._sink_ids.copy()
        configure_logging(settings)
        assert init_logging._sink_ids == sinks
        logger.info("Serverless worker ready")
        finish_logging(settings)
        assert init_logging._sink_ids == sinks
        assert capsys.readouterr().err == "INFO:     Serverless worker ready\n"
        logs = list(tmp_path.glob("*.jsonl"))
        assert len(logs) == {"none": 0, "combined": 1, "split": 3}[files]
        records = [json.loads(line)["record"] for path in logs for line in path.read_text().splitlines()]
        if files != "none":
            assert any(record["message"] == "Serverless worker ready" for record in records)
    finally:
        configure_logging(Settings(), enqueue=False)


@pytest.mark.parametrize("platform", ["VERCEL", "AWS_LAMBDA_FUNCTION_NAME"])
def test_cold_application_import_and_lifespan_work_without_posix_semaphores(platform):
    environment = os.environ.copy()
    for name in ("VERCEL", "AWS_LAMBDA_FUNCTION_NAME", "LOG_DIR", "PYTHONPATH"):
        environment.pop(name, None)
    environment.update({platform: "1" if platform == "VERCEL" else "test-function", "TESTING": "true", "DEV_TOOLS": "false"})
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            """
import multiprocessing

def unavailable_queue(*args, **kwargs):
    raise FileNotFoundError("POSIX semaphores are unavailable")

multiprocessing.SimpleQueue = unavailable_queue

import app
from fastapi.testclient import TestClient

with TestClient(app.app) as client:
    for path in ("/", "/_dash-layout", "/_dash-dependencies"):
        response = client.get(path)
        assert response.status_code == 200, (path, response.text[:200])
    with client.websocket_connect("/socket.io/?EIO=4&transport=websocket", headers={"upgrade": "websocket"}) as ws:
        assert ws.receive_text().startswith("0")
        ws.send_text("40")
        assert ws.receive_text().startswith("40")
    with client.websocket_connect("/_dash-ws-callback", headers={"origin": "http://testserver"}):
        pass
print("Serverless application checks passed")
""",
        ],
        cwd=DOCS_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=45,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "Serverless application checks passed" in result.stdout
    assert "Traceback" not in result.stderr
