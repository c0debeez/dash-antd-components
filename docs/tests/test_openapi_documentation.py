"""The API explorer is a native Dash page with bounded OpenAPI inspection."""

import shutil
import subprocess
from pathlib import Path

from fastapi.testclient import TestClient
from src.callbacks.app.routing import resolve_route
from src.layouts.openapi import body_example, directory_items, openapi_page
from src.utils.openapi import operations, resolve_reference, schema_example

from src import create_app


def test_browser_request_serialization_contracts():
    node = shutil.which("node")
    assert node is not None, "Node.js is required by the documentation build and request contract tests"
    subprocess.run(  # noqa: S603 - fixed local test script; no user-supplied arguments.
        [node, "--test", str(Path(__file__).with_name("openapi_runtime.test.cjs"))], check=True
    )


def test_documentation_uses_dash_and_shared_config_provider():
    app = create_app({"TESTING": True, "DEV_TOOLS": True})
    with TestClient(app) as client:
        response = client.get("/docs")
        assert response.status_code == 200
        assert "_dash-renderer" in response.text
        assert "swagger-ui" not in response.text
        for asset in ("/assets/js/openapi.js", "/assets/css/openapi.css"):
            assert client.get(asset).status_code == 200
        schema = client.get("/api/openapi.json").json()
        assert "/docs" not in schema["paths"]
        assert set(schema["paths"]) == set(app.openapi()["paths"])
    assert resolve_route("/docs", None, api_docs_enabled=True)[0] == {"kind": "openapi", "key": "openapi"}
    assert openapi_page(lambda path: path, "zh-cn").to_plotly_json()["props"]["id"] == "openapi-explorer"
    request_callback = app.state.dash.callback_map[
        next(key for key in app.state.dash.callback_map if "openapi-status.children" in key)
    ]
    assert "callback" not in request_callback


def test_local_references_cycles_and_composed_request_examples():
    document = {
        "components": {
            "schemas": {
                "Node": {"type": "object", "properties": {"next": {"$ref": "#/components/schemas/Node"}}},
                "a/b": {"type": "string", "default": "escaped"},
            }
        }
    }
    assert resolve_reference({"$ref": "#/components/schemas/a~1b"}, document)["default"] == "escaped"
    assert resolve_reference({"$ref": "https://external.invalid/schema"}, document)["$ref"].startswith("https:")
    assert len(str(schema_example({"$ref": "#/components/schemas/Node"}, document))) < 200
    schema = {
        "allOf": [
            {"type": "object", "properties": {"id": {"type": "integer", "readOnly": True}, "name": {"default": "test"}}},
            {"type": "object", "properties": {"state": {"anyOf": [{"type": "null"}, {"enum": ["ready"]}]}}},
        ]
    }
    assert schema_example(schema, {}) == {"name": "test", "state": "ready"}
    assert schema_example({"type": ["string", "null"]}, {}) == ""


def test_path_parameter_overrides_search_and_media_examples():
    document = {
        "paths": {
            "/pets/{id}": {
                "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
                "get": {"tags": ["Pets"], "summary": "Find pet", "parameters": [{"name": "id", "in": "path", "example": 3}]},
                "post": {"requestBody": {"content": {"application/json": {"example": {"name": "Cat"}}}}},
            }
        }
    }
    items = operations(document)
    assert len(items) == 2
    assert len(items[0]["parameters"]) == 1
    assert items[0]["parameters"][0]["example"] == 3
    assert directory_items(items, "find")[0]["children"][0]["key"] == "GET /pets/{id}"
    assert directory_items(items, "missing") == []
    assert body_example(items[1], "application/json", document) == '{\n  "name": "Cat"\n}'
