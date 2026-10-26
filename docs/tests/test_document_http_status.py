"""Only registered document routes return successful Dash HTML shells."""

import asyncio
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from src.extensions.document_routes import DocumentRoutingMiddleware

from src import create_app


@pytest.mark.parametrize(
    "path,status",
    [
        ("/", 200),
        ("/components/button", 200),
        ("/components/button/", 200),
        ("/examples/button-icon", 200),
        ("/components", 200),
        ("/docs", 200),
        ("/api/docs", 404),
        ("/components/missing", 404),
        ("/examples/missing", 404),
        ("/wrong/components/button", 404),
        ("/api/unknown", 404),
    ],
)
def test_document_shell_http_status_matches_registered_paths(path, status):
    with TestClient(create_app({"TESTING": True, "DEV_TOOLS": True})) as client:
        response = client.get(path)
    assert response.status_code == status
    assert "text/html" in response.headers["content-type"]
    assert "_dash-renderer" in response.text


@pytest.mark.parametrize(
    "path", ["/docs", "/api/openapi.json", "/_dash-layout", "/_dash-dependencies", "/assets/images/logo.svg"]
)
def test_registered_api_assets_and_dash_routes_are_not_reclassified(path):
    with TestClient(create_app({"TESTING": True, "DEV_TOOLS": True})) as client:
        assert client.get(path).status_code == 200


@pytest.mark.parametrize(
    "method,content_type,route,path,expected",
    [
        ("HEAD", "text/html", "/docs/{path:path}", "/docs/missing", 404),
        ("GET", "text/html", "/docs/{path:path}", "/docs/", 200),
        ("GET", "text/html", "/api/html", "/api/html", 200),
        ("GET", "application/json", "/{path:path}", "/missing", 200),
        ("POST", "text/html", "/{path:path}", "/missing", 200),
    ],
)
def test_status_rewrite_is_limited_to_document_get_and_head(method, content_type, route, path, expected):
    messages = []

    async def endpoint(scope, receive, send):
        scope["route"] = SimpleNamespace(path=route)
        await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", content_type.encode())]})
        await send({"type": "http.response.body", "body": b"unchanged"})

    async def receive():
        raise AssertionError("Document routing must not read the body")

    async def send(message):
        messages.append(message)

    middleware = DocumentRoutingMiddleware(endpoint, frozenset({"/docs/"}), route_prefix="/docs")
    asyncio.run(middleware({"type": "http", "method": method, "path": path}, receive, send))
    assert messages[0]["status"] == expected
    assert messages[1]["body"] == b"unchanged"
