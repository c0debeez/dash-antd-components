"""API documentation is a development-only capability, not just a hidden link."""

import json
import socket

import pytest
from fastapi.testclient import TestClient
from src.callbacks.app.routing import resolve_route

from src import create_app


@pytest.mark.parametrize("dev_tools", [False, True])
def test_api_docs_routes_chrome_and_callbacks_follow_development_mode(dev_tools):
    app = create_app({"TESTING": True, "DEV_TOOLS": dev_tools})
    with TestClient(app) as client:
        for path in ("/docs", "/docs/", "/api/openapi.json"):
            assert client.get(path).status_code == (200 if dev_tools else 404), path
        layout = json.dumps(client.get("/_dash-layout").json())
        index = client.get("/").text
        assert client.get("/components/button").status_code == 200
        assert client.get("/api/button-download").status_code == 200
    assert ('"header-api-docs"' in layout) is dev_tools
    assert ('"header-api-tooltip"' in layout) is dev_tools
    assert ('"api_docs_enabled": true' in layout) is dev_tools
    assert ("/assets/js/openapi.js" in index) is dev_tools
    assert ("/assets/css/openapi.css" in index) is dev_tools
    assert any("openapi-status.children" in key for key in app.state.dash.callback_map) is dev_tools
    assert any("header-api-docs" in key for key in app.state.dash.callback_map) is dev_tools
    assert app.openapi_url == ("/api/openapi.json" if dev_tools else None)
    assert app.state.dash._config()["ui"] is dev_tools
    assert resolve_route("/docs", None, api_docs_enabled=dev_tools)[0]["kind"] == ("openapi" if dev_tools else "not-found")


def test_production_rejects_forged_openapi_navigation():
    app = create_app({"TESTING": True, "DEV_TOOLS": False})
    callback = next(key for key in app.state.dash.callback_map if "content.data-route-ready" in key)
    with TestClient(app) as client:
        response = client.post(
            "/_dash-update-component",
            json={
                "output": callback,
                "outputs": [
                    {"id": "content", "property": name} for name in ("children", "data-route-ready", "data-rendered-locale")
                ],
                "changedPropIds": ["route.data"],
                "inputs": [
                    {"id": "route", "property": "data", "value": {"kind": "openapi", "key": "openapi"}},
                    {"id": "locale", "property": "data", "value": "zh-cn"},
                ],
                "state": [
                    {"id": "content", "property": "data-route-ready", "value": "false"},
                    {"id": "content", "property": "data-rendered-locale", "value": "zh-cn"},
                ],
            },
        )
    assert response.status_code == 200
    content = response.json()["response"]["content"]
    assert content["data-route-ready"] == "not-found:/docs"
    assert "openapi-explorer" not in json.dumps(content)


def test_production_browser_hides_api_docs_and_rejects_navigation(dash_duo):
    app = create_app({"TESTING": True, "DEV_TOOLS": False})
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app.state.dash, port=port)
    dash_duo.driver.get(f"{dash_duo.server_url}/components/button")
    dash_duo.wait_for_element("#document-anchor", timeout=30)
    assert not dash_duo.find_elements("#header-api-docs")
    dash_duo.driver.get(f"{dash_duo.server_url}/docs")
    dash_duo.wait_for_element('#content[data-route-ready="not-found:/docs"]', timeout=30)
    assert not dash_duo.find_elements("#openapi-explorer")
    assert not dash_duo.find_elements("#header-api-docs")
    assert [entry for entry in dash_duo.get_logs() if entry.get("source") != "network"] == []
