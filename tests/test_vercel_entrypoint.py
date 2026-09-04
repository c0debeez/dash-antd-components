import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from fastapi import FastAPI
from socketio import ASGIApp

from docs.app import app, fastapi_app, main

ROOT = Path(__file__).resolve().parents[1]


def test_vercel_entrypoint_exports_documentation_asgi_app():
    assert isinstance(fastapi_app, FastAPI)
    assert isinstance(app, ASGIApp)
    assert fastapi_app.state.asgi is app
    assert fastapi_app.state.dash.server is fastapi_app
    assert fastapi_app.state.socketio.async_mode == "asgi"


def test_docs_app_main_runs_the_uvicorn_development_server(monkeypatch):
    dev_tool_calls = []
    uvicorn_calls = []
    dash_app = fastapi_app.state.dash
    monkeypatch.setattr(dash_app, "enable_dev_tools", lambda **kwargs: dev_tool_calls.append(kwargs))
    monkeypatch.setattr("docs.app.uvicorn.run", lambda application, **kwargs: uvicorn_calls.append((application, kwargs)))

    main()

    assert dev_tool_calls == [{"debug": True, "dev_tools_ui": False}]
    assert uvicorn_calls == [
        (
            "app:app",
            {
                "host": "127.0.0.1",
                "port": 8050,
                "reload": True,
            },
        )
    ]


def test_vercel_configures_the_documentation_fastapi_function():
    config = json.loads((ROOT / "docs" / "vercel.json").read_text(encoding="utf-8"))

    assert config["framework"] == "fastapi"
    assert config["functions"] == {"app.py": {"maxDuration": 300}}
    assert "builds" not in config


def test_docs_directory_runs_as_standalone_vercel_root(tmp_path):
    deployment_root = tmp_path / "docs"
    shutil.copytree(ROOT / "docs", deployment_root)
    probe = (
        "import app; "
        "from fastapi.testclient import TestClient; "
        "client = TestClient(app.fastapi_app); "
        "assert client.get('/').status_code == 200; "
        "assert client.get('/assets/images/logo.svg').status_code == 200"
    )

    environment = os.environ.copy()
    environment.pop("REACT_VERSION", None)
    subprocess.run(  # noqa: S603 - executable is the current trusted Python interpreter.
        [sys.executable, "-c", probe], cwd=deployment_root, check=True, env=environment
    )
