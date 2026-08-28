from flask import Flask
from flask_babel import get_locale

from docs import create_app
from docs.core.paths import ASSETS_PATH, DOCS_ROOT, MARKDOWN_PATH, is_local_component_import
from docs.extensions import api
from docs.extensions.init_dash import dash_app
from docs.i18n import document_text


def test_create_app_configures_flask_babel():
    app = create_app({"TESTING": True})

    assert isinstance(app, Flask)
    assert app.config["TESTING"] is True
    assert "babel" in app.extensions
    assert "dash" in app.extensions
    assert "flask-smorest" in app.extensions
    assert app.config["API_TITLE"]
    assert app.config["API_VERSION"]
    assert app.config["OPENAPI_VERSION"] == "3.0.3"
    assert "translate" not in app.cli.commands

    with app.test_request_context("/", headers={"Accept-Language": "en-US,en;q=0.9"}):
        assert str(get_locale()) == "en_US"
        assert document_text("ui.overview", "zh-cn") == "概览"
        assert document_text("ui.overview", "en-us") == "Overview"


def test_docs_use_dedicated_markdown_root_and_local_component_resources():
    assert (MARKDOWN_PATH / "general" / "button.md").is_file()
    assert dash_app.config.serve_locally is is_local_component_import()


def test_docs_static_assets_are_grouped_by_file_type():
    expected_assets = (
        "css/bundle.css",
        "fonts/alibaba-sans.woff2",
        "images/heart.svg",
        "images/logo.svg",
        "images/panda.svg",
        "js/bundle.js",
    )

    assert all((ASSETS_PATH / relative_path).is_file() for relative_path in expected_assets)
    assert {path.name for path in ASSETS_PATH.iterdir() if path.is_file()} == {"favicon.ico"}
    assert (DOCS_ROOT / "fonts" / "alibaba-sans.woff2").is_file()

    client = create_app({"TESTING": True}).test_client()
    assert all(client.get(f"/assets/{relative_path}").status_code == 200 for relative_path in expected_assets)
    index = client.get("/").data
    assert b"/assets/css/bundle.css" in index
    assert b"/assets/js/bundle.js" in index


def test_sse_routes_are_registered_on_the_final_flask_app():
    app = create_app({"TESTING": True})
    client = app.test_client()
    cases = (
        ("GET", "/api/event-source-get", None, b"data: GET message 1"),
        ("POST", "/api/event-source-post", {"message": "test"}, b"data: test 1"),
        ("GET", "/markdown-sse?locale=en-us", None, b"data: # SSE streaming Markdown"),
        ("GET", "/markdown-syntax-sse?demo=link&locale=en-us", None, b"data: Learn more"),
    )

    for method, path, payload, expected in cases:
        response = client.open(path, method=method, json=payload, buffered=False)
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "text/event-stream; charset=utf-8"
        assert response.headers["Cache-Control"] == "no-cache, no-transform"
        assert response.headers["X-Accel-Buffering"] == "no"
        chunk = next(iter(response.response))
        assert expected in (chunk.encode() if isinstance(chunk, str) else chunk)
        response.close()


def test_documentation_endpoints_are_registered_with_smorest_blueprint():
    app = create_app({"TESTING": True})
    endpoints = {
        rule.rule: rule.endpoint
        for rule in app.url_map.iter_rules()
        if rule.rule.startswith("/api/") or rule.rule.startswith("/markdown-")
    }

    assert endpoints == {
        "/api/button-download": "documentation-examples.ButtonDownload",
        "/api/event-source-get": "documentation-examples.EventSourceGet",
        "/api/event-source-post": "documentation-examples.EventSourcePost",
        "/api/openapi.json": "api-docs.openapi_json",
        "/markdown-sse": "documentation-markdown.MarkdownStream",
        "/markdown-syntax-sse": "documentation-markdown.MarkdownSyntaxStream",
    }
    spec = api.spec
    assert spec is not None
    assert set(spec.to_dict()["paths"]) == set(endpoints) - {"/api/openapi.json"}
