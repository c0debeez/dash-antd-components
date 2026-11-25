import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import tomllib
from app import app, server
from fastapi import FastAPI
from fastapi.testclient import TestClient
from fastapi_cli import cli
from socketio import ASGIApp
from src.extensions.websocket_logging import WebSocketLoggingMiddleware
from typer.testing import CliRunner

from src import create_app

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("vercel", [None, "0", "1"])
@pytest.mark.parametrize("dev_tools", [False, True])
def test_component_resource_delivery_depends_on_vercel_not_debug_mode(monkeypatch, vercel, dev_tools):
    if vercel is None:
        monkeypatch.delenv("VERCEL", raising=False)
    else:
        monkeypatch.setenv("VERCEL", vercel)
    application = create_app({"TESTING": True, "DEV_TOOLS": dev_tools})
    serve_locally = vercel != "1"
    assert application.state.dash.config.serve_locally is serve_locally
    with TestClient(application) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert ("https://unpkg.com/dash-ant-design@" in response.text) is not serve_locally
        assert ("/_dash-component-suites/dash_antd_components/dash_antd_components.v" in response.text) is serve_locally
        assert "/assets/css/bundle.css" in response.text
        assert client.get("/assets/images/logo.svg").status_code == 200


def test_vercel_entrypoint_exports_documentation_asgi_app():
    assert isinstance(server, FastAPI)
    assert isinstance(app, WebSocketLoggingMiddleware)
    assert isinstance(app.app, ASGIApp)
    assert server.state.asgi is app
    assert server.state.dash.server is server
    assert server.state.socketio.async_mode == "asgi"

    client = TestClient(app)
    assert client.get("/").status_code == 200
    assert client.get("/assets/images/logo.svg").status_code == 200


@pytest.mark.parametrize("command", ["dev", "run"])
def test_fastapi_cli_uses_outer_asgi_entrypoint_without_constructing_parent_app(monkeypatch, command):
    uvicorn_calls = []

    def unexpected_factory(*args, **kwargs):
        raise AssertionError("CLI discovery must not construct an app in the reload supervisor")

    monkeypatch.chdir(ROOT)
    monkeypatch.delenv("FASTAPI_ENV", raising=False)
    monkeypatch.setattr("src.create_app", unexpected_factory)
    monkeypatch.setattr("uvicorn.run", lambda **kwargs: uvicorn_calls.append(kwargs))
    args = [command, "--host", "127.0.0.1", "--port", "8050"]
    if command == "dev":
        args.extend(["--reload-dir", "src"])
    result = CliRunner().invoke(cli.app, args)
    assert result.exit_code == 0, result.output
    assert len(uvicorn_calls) == 1
    call = uvicorn_calls[0]
    assert call["app"] == "app:app"
    assert call["host"] == "127.0.0.1"
    assert call["port"] == 8050
    assert call["reload"] is (command == "dev")
    assert call["reload_dirs"] == ([str(ROOT / "src")] if command == "dev" else None)


def test_vercel_configures_the_documentation_fastapi_function():
    config = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    assert config["framework"] == "fastapi"
    assert project["tool"]["vercel"]["entrypoint"] == "app:app"
    assert project["tool"]["fastapi"]["entrypoint"] == "app:app"
    assert config["functions"] == {"app.py": {"maxDuration": 300}}
    assert config["buildCommand"] == "python scripts/prepare_vercel.py"
    assert config["env"]["DEV_TOOLS"] == "false"
    assert "builds" not in config


def test_docs_dependencies_use_the_root_workspace_lock():
    root = tomllib.loads((ROOT.parent / "pyproject.toml").read_text(encoding="utf-8"))
    docs = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert set(root["tool"]["uv"]["workspace"]["members"]) == {"docs"}
    assert root["project"]["name"] == "dash-ant-design"
    assert "dash>=3.0.0" in root["project"]["dependencies"]
    assert not any(dependency.startswith("dash-devtools-plus") for dependency in root["project"]["dependencies"])
    assert docs["project"]["name"] == "docs"
    assert {"dash-ant-design==0.1.3", "dash-splash-plugin==0.1.0"} <= set(docs["project"]["dependencies"])
    assert root["tool"]["uv"]["sources"]["dash-ant-design"] == {"workspace": True}
    assert docs["tool"]["uv"]["package"] is False
    assert "dash-devtools-plus>=0.1.4" in docs["project"]["dependencies"]
    assert docs["tool"]["uv"].get("sources", {}) == {}
    assert not (ROOT / "requirements.txt").exists()
    assert not (ROOT / "uv.lock").exists()
    lock = tomllib.loads((ROOT.parent / "uv.lock").read_text(encoding="utf-8"))
    package_sources = {package["name"]: package["source"] for package in lock["package"]}
    assert package_sources["dash-ant-design"] == {"editable": "."}
    assert package_sources["docs"] == {"virtual": "docs"}
    assert package_sources["dash-splash-plugin"] == {"registry": "https://pypi.org/simple"}
    assert package_sources["dash-devtools-plus"] == {"registry": "https://pypi.org/simple"}
    assert not (ROOT.parent / "packages/dash-devtools-plus").exists()
    assert (ROOT / ".python-version").read_text().strip() == "3.13"
    config = json.loads((ROOT / "pyrightconfig.json").read_text())
    assert config["venvPath"] == ".."
    assert config["venv"] == ".venv"


def test_docs_dependency_sources_do_not_require_parent_or_sibling_checkouts():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    sources = project["tool"]["uv"].get("sources", {})
    assert "dash-ant-design" not in sources
    assert "dash-splash-plugin" not in sources
    assert all(not ({"workspace", "path", "editable"} & source.keys()) for source in sources.values())


def test_docs_tasks_and_javascript_dependencies_are_owned_by_docs():
    component = json.loads((ROOT.parent / "package.json").read_text(encoding="utf-8"))
    docs_package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    docs_project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    workspace = (ROOT.parent / "pnpm-workspace.yaml").read_text(encoding="utf-8")

    assert "typescript" in component["devDependencies"]
    assert {"@tailwindcss/cli", "tailwindcss", "pyright"}.isdisjoint(component["devDependencies"])
    assert not any(name.startswith("docs:") or name.endswith(":docs") for name in component["scripts"])
    assert {"@tailwindcss/cli", "tailwindcss", "pyright"} <= docs_package["devDependencies"].keys()
    assert docs_package["private"] is True
    assert docs_package["scripts"]["typecheck"] == "pyright --project pyrightconfig.json"
    assert docs_package["scripts"]["build:css"].startswith("tailwindcss ")
    assert "docs" in workspace
    assert not list(ROOT.glob("pnpm-*"))
    tasks = docs_project["tool"]["poe"]["tasks"]
    assert tasks["build"] == ["translate-compile", "generate", "subset-font", "build-css"]
    assert tasks["check"] == ["translate-check", "docgen-check"]
    assert tasks["serve"] == {
        "cmd": "fastapi dev --host 127.0.0.1 --port 8050 --reload-dir src",
        "env": {"DEV_TOOLS": "true"},
    }
    assert "fastapi-cli" in " ".join(docs_project["dependency-groups"]["dev"])
    assert not any(dependency.startswith("fastapi-cli") for dependency in docs_project["project"]["dependencies"])
    assert "poethepoet" in " ".join(docs_project["dependency-groups"]["dev"])
    assert (ROOT.parent / "pnpm-lock.yaml").exists()


def test_project_directory_runs_as_standalone_vercel_root(tmp_path):
    deployment_root = tmp_path / "deployment"
    deployment_root.mkdir()
    shutil.copytree(ROOT / "src", deployment_root / "src")
    shutil.copy2(ROOT / "app.py", deployment_root / "app.py")
    probe = (
        "import app, re; "
        "from fastapi.testclient import TestClient; "
        "client = TestClient(app.app); "
        "response = client.get('/'); "
        "assert response.status_code == 200; "
        "assert re.search(r'/dash/deps/react@18\\.v[^/]+\\.3\\.1\\.min\\.js', response.text); "
        "assert re.search(r'/dash/deps/react-dom@18\\.v[^/]+\\.3\\.1\\.min\\.js', response.text); "
        "assert client.get('/assets/images/logo.svg').status_code == 200"
    )

    environment = os.environ.copy()
    environment.pop("REACT_VERSION", None)
    subprocess.run(  # noqa: S603 - executable is the current trusted Python interpreter.
        [sys.executable, "-c", probe], cwd=deployment_root, check=True, env=environment
    )
