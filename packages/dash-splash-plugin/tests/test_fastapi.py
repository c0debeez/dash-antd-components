"""Exercise optional Dash 4 backends with their real request context."""

import inspect

import pytest
from dash import Dash, html

from dash_splash_plugin import reset_config, setup

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
if "backend" not in inspect.signature(Dash).parameters:
    pytest.skip("FastAPI backends require Dash 4", allow_module_level=True)

from fastapi import FastAPI
from fastapi.testclient import TestClient


@pytest.mark.parametrize("prefix", ["/", "/docs/"])
def test_fastapi_serves_antd_resource_with_request_prefix(prefix):
    reset_config()
    setup(loader="antd")
    try:
        server = FastAPI()
        request_prefix = f"/proxy{prefix}"
        app = Dash(__name__, server=server, backend="fastapi",
                   routes_pathname_prefix=prefix,
                   requests_pathname_prefix=request_prefix)
        app.layout = html.Div("Ready")
        # Match the docs app's initialization before TestClient builds middleware.
        app._setup_server()
        client = TestClient(server)

        index = client.get(prefix)
        assert index.status_code == 200
        assert f'src="{request_prefix}_dash-startup-loading/antd.js?' in index.text
        response = client.get(f"{prefix}_dash-startup-loading/antd.js")
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/javascript")
        assert "attachShadow" in response.text
        assert 'host.style.width="20px"' in response.text
        assert response.headers["cache-control"] == "public, max-age=31536000, immutable"
        assert client.get(f"{prefix}_dash-startup-loading/unknown.js").status_code == 404
    finally:
        reset_config()
