import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import tomllib
from app import app, fastapi_app, main
from fastapi import FastAPI
from fastapi.testclient import TestClient
from socketio import ASGIApp

ROOT = Path(__file__).resolve().parents[1]


def test_vercel_entrypoint_exports_documentation_asgi_app():
    assert isinstance(fastapi_app, FastAPI)
    assert isinstance(app, ASGIApp)
    assert fastapi_app.state.asgi is app
    assert fastapi_app.state.dash.server is fastapi_app
    assert fastapi_app.state.socketio.async_mode == "asgi"

    client = TestClient(app)
    assert client.get("/").status_code == 200
    assert client.get("/assets/images/logo.svg").status_code == 200


def test_docs_app_main_runs_the_uvicorn_development_server(monkeypatch):
    uvicorn_calls = []
    dev_tool_calls = []
    monkeypatch.setattr(
        "app.uvicorn.run",
        lambda application, **kwargs: uvicorn_calls.append((application, kwargs)),
    )
    monkeypatch.setattr(
        fastapi_app.state.dash,
        "enable_dev_tools",
        lambda **kwargs: dev_tool_calls.append(kwargs),
    )
    monkeypatch.delenv("DOCS_DEV_TOOLS", raising=False)

    main()

    assert uvicorn_calls == [
        (
            "app:app",
            {
                "host": "127.0.0.1",
                "port": 8050,
                "reload": True,
                "reload_excludes": [str(ROOT.parent / ".venv"), str(ROOT / ".venv")],
            },
        )
    ]
    assert dev_tool_calls == []
    assert os.environ["DOCS_DEV_TOOLS"] == "true"


def test_vercel_configures_the_documentation_fastapi_function():
    config = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))

    assert config["framework"] == "fastapi"
    assert config["functions"] == {"app.py": {"maxDuration": 300, "excludeFiles": "src/assets/official/**"}}
    assert config["buildCommand"] == "python scripts/prepare_vercel.py"
    assert "builds" not in config


def test_docs_requirements_share_the_root_dependency_group():
    pyproject = tomllib.loads((ROOT.parent / "pyproject.toml").read_text(encoding="utf-8"))
    requirements = {
        line for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines() if line and not line.startswith("#")
    }
    assert requirements == {"-e ..", *pyproject["dependency-groups"]["docs"]}
    assert not (ROOT / "pyproject.toml").exists()
    assert not (ROOT / "uv.lock").exists()
    assert (ROOT / ".python-version").read_text().strip() == "3.13"
    config = json.loads((ROOT / "pyrightconfig.json").read_text())
    assert config["venvPath"] == ".."
    assert config["venv"] == ".venv"


def test_docs_javascript_dependencies_and_commands_use_the_root_project():
    package = json.loads((ROOT.parent / "package.json").read_text(encoding="utf-8"))
    assert {"@tailwindcss/cli", "tailwindcss", "pyright", "typescript"} <= package["devDependencies"].keys()
    assert not (ROOT / "package.json").exists()
    assert not list(ROOT.glob("pnpm-*"))
    assert package["scripts"]["typecheck:docs"] == "pyright --project docs/pyrightconfig.json"
    assert package["scripts"]["docs:build:css"].startswith("cd docs && tailwindcss ")
    assert "docs:build:css" in package["scripts"]["build:docs"]
    assert "docs:check:requirements" in package["scripts"]["check:docs"]
    assert (ROOT.parent / "pnpm-lock.yaml").exists()


def test_project_directory_runs_as_standalone_vercel_root(tmp_path):
    deployment_root = tmp_path / "deployment"
    deployment_root.mkdir()
    shutil.copytree(ROOT / "src", deployment_root / "src")
    shutil.copy2(ROOT / "app.py", deployment_root / "app.py")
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
