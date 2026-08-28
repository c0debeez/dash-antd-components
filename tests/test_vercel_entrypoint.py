import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from flask import Flask

from docs.app import app

ROOT = Path(__file__).resolve().parents[1]


def test_vercel_entrypoint_exports_documentation_wsgi_app():
    assert isinstance(app, Flask)
    assert "babel" in app.extensions
    assert "dash" in app.extensions
    assert "flask-smorest" in app.extensions


def test_vercel_configures_the_documentation_flask_function():
    config = json.loads((ROOT / "docs" / "vercel.json").read_text(encoding="utf-8"))

    assert config["framework"] == "flask"
    assert config["functions"] == {"app.py": {"maxDuration": 60}}
    assert "builds" not in config


def test_docs_directory_runs_as_standalone_vercel_root(tmp_path):
    deployment_root = tmp_path / "docs"
    shutil.copytree(ROOT / "docs", deployment_root)
    probe = (
        "import app; "
        "client = app.app.test_client(); "
        "assert client.get('/').status_code == 200; "
        "assert client.get('/assets/images/logo.svg').status_code == 200"
    )

    environment = os.environ.copy()
    environment.pop("REACT_VERSION", None)
    subprocess.run(  # noqa: S603 - executable is the current trusted Python interpreter.
        [sys.executable, "-c", probe], cwd=deployment_root, check=True, env=environment
    )
