import json
import os
import re
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import tomllib
from app import app, fastapi_app, main
from fastapi import FastAPI
from fastapi.testclient import TestClient
from socketio import ASGIApp
from src.extensions.websocket_logging import WebSocketLoggingMiddleware
from uvicorn import Config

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
    assert isinstance(fastapi_app, FastAPI)
    assert isinstance(app, WebSocketLoggingMiddleware)
    assert isinstance(app.app, ASGIApp)
    assert fastapi_app.state.asgi is app
    assert fastapi_app.state.dash.server is fastapi_app
    assert fastapi_app.state.socketio.async_mode == "asgi"

    client = TestClient(app)
    assert client.get("/").status_code == 200
    assert client.get("/assets/images/logo.svg").status_code == 200


@pytest.mark.parametrize("dev_tools", [False, True])
def test_docs_app_main_respects_the_configured_development_mode(monkeypatch, dev_tools):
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
    monkeypatch.setenv("DEV_TOOLS", str(dev_tools).lower())

    main()

    assert uvicorn_calls == [
        (
            "app:app",
            {
                "host": "127.0.0.1",
                "port": 8050,
                "reload": dev_tools,
                "reload_dirs": [str(ROOT)] if dev_tools else None,
                "reload_excludes": [str(ROOT / name) for name in ("tests", "scripts", "public") if (ROOT / name).is_dir()]
                if dev_tools
                else None,
                "log_config": None,
                "access_log": False,
            },
        )
    ]
    assert dev_tool_calls == []
    assert os.environ["DEV_TOOLS"] == str(dev_tools).lower()
    monkeypatch.chdir(ROOT)
    Config("app:app", reload=True)


@pytest.mark.parametrize("module_name", ["__main__", "__mp_main__"])
def test_reload_entrypoints_do_not_construct_an_application(monkeypatch, module_name):
    calls = []

    def unexpected_factory(*args, **kwargs):
        raise AssertionError("The reloader must leave app creation to the ASGI module import")

    monkeypatch.setattr("src.create_app", unexpected_factory)
    monkeypatch.setattr("uvicorn.run", lambda *args, **kwargs: calls.append((args, kwargs)))
    monkeypatch.setenv("DEV_TOOLS", "false")
    namespace = runpy.run_path(str(ROOT / "app.py"), run_name=module_name)
    assert "fastapi_app" not in namespace
    assert "app" not in namespace
    assert len(calls) == (1 if module_name == "__main__" else 0)


def test_vercel_configures_the_documentation_fastapi_function():
    config = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    assert config["framework"] == "fastapi"
    assert project["tool"]["vercel"]["entrypoint"] == "app:app"
    assert config["functions"] == {"app.py": {"maxDuration": 300}}
    assert config["buildCommand"] == "python scripts/prepare_vercel.py"
    assert config["env"]["DEV_TOOLS"] == "false"
    assert "builds" not in config


def test_docs_dependencies_use_the_root_workspace_lock():
    root = tomllib.loads((ROOT.parent / "pyproject.toml").read_text(encoding="utf-8"))
    docs = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert set(root["tool"]["uv"]["workspace"]["members"]) == {"docs"}
    assert root["project"]["name"] == "dash-ant-design"
    assert root["project"]["dependencies"] == ["dash>=3.0.0"]
    assert docs["project"]["name"] == "dash-ant-design-docs"
    assert {"dash-ant-design==0.1.3", "dash-splash-plugin==0.1.0"} <= set(docs["project"]["dependencies"])
    assert root["tool"]["uv"]["sources"]["dash-ant-design"] == {"workspace": True}
    assert docs["tool"]["uv"]["package"] is False
    devtools = docs["tool"]["uv"]["sources"]["dash-devtools-plus"]
    assert devtools["git"] == "https://github.com/c0debeez/dash-devtools-plus.git"
    assert re.fullmatch(r"[0-9a-f]{40}", devtools["rev"])
    assert set(devtools) == {"git", "rev"}
    assert docs["tool"]["uv"]["sources"] == {
        "dash-devtools-plus": devtools,
    }
    assert not (ROOT / "requirements.txt").exists()
    assert not (ROOT / "uv.lock").exists()
    lock = tomllib.loads((ROOT.parent / "uv.lock").read_text(encoding="utf-8"))
    package_sources = {package["name"]: package["source"] for package in lock["package"]}
    assert package_sources["dash-ant-design"] == {"editable": "."}
    assert package_sources["dash-ant-design-docs"] == {"virtual": "docs"}
    assert package_sources["dash-splash-plugin"] == {"registry": "https://pypi.org/simple"}
    assert package_sources["dash-devtools-plus"] == {"git": f"{devtools['git']}?rev={devtools['rev']}#{devtools['rev']}"}
    assert not (ROOT.parent / "packages/dash-devtools-plus").exists()
    assert (ROOT / ".python-version").read_text().strip() == "3.13"
    config = json.loads((ROOT / "pyrightconfig.json").read_text())
    assert config["venvPath"] == ".."
    assert config["venv"] == ".venv"


def test_docs_dependency_sources_do_not_require_parent_or_sibling_checkouts():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    sources = project["tool"]["uv"]["sources"]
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
    assert tasks["serve"] == "python app.py"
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
        "client = TestClient(app.fastapi_app); "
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
