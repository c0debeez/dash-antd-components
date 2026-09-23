from fastapi import FastAPI
from fastapi.testclient import TestClient

from docs import create_app
from docs.src.config import (
    ASSETS_PATH,
    DOCS_ROOT,
    FONT_SOURCE_PATH,
    GENERATED_PATH,
    LOCALE_PATH,
    MARKDOWN_PATH,
    SOURCE_ROOT,
)
from docs.src.utils.i18n import document_text, normalize_locale, translate


def test_create_app_configures_fastapi_integrations():
    app = create_app({"TESTING": True})

    assert isinstance(app, FastAPI)
    assert app.state.settings.testing is True
    assert app.state.dash.server is app
    assert app.state.socketio.async_mode == "asgi"
    assert app.state.asgi.other_asgi_app is app
    assert app.title == "OpenAPI Documentation"
    assert app.version == "v0.0.1"
    assert app.openapi_url == "/api/openapi.json"


def test_dash_translations_use_explicit_normalized_locale():
    create_app({"TESTING": True})

    assert normalize_locale("en") == "en-us"
    assert normalize_locale("en-GB") == "en-us"
    assert normalize_locale("zh-TW") == "zh-cn"
    assert normalize_locale({"locale": "en_US"}) == "en-us"
    assert translate("missing.translation", "en-us", "Fallback") == "Fallback"
    assert translate("ui.overview", "zh-cn") == "概览"
    assert translate("ui.overview", "en-us") == "Overview"
    assert document_text("ui.overview", "zh-cn") == "概览"
    assert document_text("ui.overview", "en-us") == "Overview"


def test_initial_locale_prefers_storage_then_browser_language():
    with TestClient(create_app({"TESTING": True})) as client:
        index = client.get("/").text

    assert "const storedLocale" in index
    assert "navigator.languages?.length" in index
    assert "storedLocale || (browserLocale?.startsWith('en') ? 'en-us' : 'zh-cn')" in index
    assert "localStorage.setItem(storageKey, JSON.stringify(value))" in index


def test_openai_client_uses_fastapi_lifespan(monkeypatch):
    from importlib import import_module

    created_with = []

    class Client:
        closed = False

        async def close(self):
            self.closed = True

    client = Client()
    module = import_module("docs.src.extensions.init_openai")
    monkeypatch.setattr(module, "AsyncOpenAI", lambda **config: created_with.append(config) or client)
    app = create_app(
        {
            "TESTING": True,
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "https://openai.example/v1",
        }
    )

    assert app.state.openai is None
    with TestClient(app):
        assert app.state.openai is client
    assert client.closed is True
    assert created_with == [{"api_key": "test-key", "base_url": "https://openai.example/v1"}]


def test_docs_use_dedicated_markdown_root_and_bundled_component_resources():
    assert (MARKDOWN_PATH / "general" / "button.md").is_file()
    assert create_app({"TESTING": True}).state.dash.config.serve_locally is True


def test_docs_source_tree_separates_documents_resources_and_public_assets():
    assert MARKDOWN_PATH == SOURCE_ROOT / "resources" / "markdown"
    assert LOCALE_PATH == SOURCE_ROOT / "resources" / "locales"
    assert FONT_SOURCE_PATH == SOURCE_ROOT / "resources" / "fonts"
    assert ASSETS_PATH == SOURCE_ROOT / "assets"
    assert GENERATED_PATH == SOURCE_ROOT / "resources" / "generated"
    assert (SOURCE_ROOT / "utils" / "renderer.py").is_file()

    for legacy_directory in ("assets", "content", "fonts", "locales", "markdown", "_generated"):
        assert not (DOCS_ROOT / legacy_directory).exists()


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
    assert (FONT_SOURCE_PATH / "alibaba-sans.woff2").is_file()

    with TestClient(create_app({"TESTING": True})) as client:
        assert all(client.get(f"/assets/{relative_path}").status_code == 200 for relative_path in expected_assets)
        index = client.get("/").content
    assert b"/assets/css/bundle.css" in index
    assert b"/assets/js/bundle.js" in index
    assert index.count(b"/assets/js/bundle.js") == 1
    assert index.index(b"/assets/js/bundle.js") < index.index(b"dash_renderer")


def test_sse_routes_are_registered_on_the_fastapi_app(monkeypatch):
    from docs.src.api.services.sse import sse_event
    from docs.src.api.views import infographic as infographic_view

    async def infographic_events(prompt, client, settings):
        del client, settings
        yield sse_event(0, prompt)

    monkeypatch.setattr(infographic_view, "generate_infographic_events", infographic_events)
    app = create_app({"TESTING": True, "OPENAI_API_KEY": "test-key"})
    cases = (
        ("GET", "/api/event-source-get", None, "data: 主题".encode()),
        ("POST", "/api/event-source-post", {"message": "test"}, b"data: Topic: tes"),
        ("GET", "/markdown-sse?locale=en-us", None, b"data: # SSE streaming Markdown"),
        ("GET", "/markdown-syntax-sse?demo=link&locale=en-us", None, b"data: Learn more"),
        ("POST", "/infographic-llm-sse", {"prompt": "infographic zh"}, b"data: infographic zh"),
        ("POST", "/infographic-llm-sse", {"prompt": "infographic en"}, b"data: infographic en"),
    )

    with TestClient(app) as client:
        for method, path, payload, expected in cases:
            with client.stream(method, path, json=payload) as response:
                assert response.status_code == 200
                assert response.headers["Content-Type"] == "text/event-stream; charset=utf-8"
                assert response.headers["Cache-Control"] == "no-cache, no-transform"
                assert response.headers["X-Accel-Buffering"] == "no"
                assert expected in next(response.iter_bytes())


def test_infographic_sse_reports_invalid_openai_model_as_an_error_event():
    app = create_app(
        {
            "TESTING": True,
            "OPENAI_API_KEY": "test-key",
            "OPENAI_MODEL": "=deepseek-ai/deepseek-v4-flash-0731",
        }
    )

    with TestClient(app) as client:
        with client.stream("POST", "/infographic-llm-sse", json={"prompt": "test"}) as response:
            body = b"".join(response.iter_bytes())

    assert response.status_code == 200
    assert b"event: llm-error" in body
    assert "模型名称不能以 '=' 开头。".encode() in body


def test_documentation_endpoints_are_registered_with_fastapi_routers():
    app = create_app({"TESTING": True})
    paths = set(app.openapi()["paths"])

    assert paths == {
        "/api/button-download",
        "/api/event-source-get",
        "/api/event-source-post",
        "/api/chart/examples",
        "/api/chart/generate",
        "/api/socketio/tasks",
        "/api/socketio/tasks/cancel",
        "/api/upload",
        "/infographic-llm-sse",
        "/markdown-sse",
        "/markdown-syntax-sse",
    }


def test_upload_endpoint_returns_metadata_without_persisting_files():
    with TestClient(create_app({"TESTING": True})) as client:
        for field_name in ("file", "avatar"):
            response = client.post(
                "/api/upload",
                files={field_name: ("example.txt", b"temporary upload", "text/plain")},
            )

            assert response.status_code == 200
            assert response.json() == {
                "success": True,
                "files": [{"name": "example.txt", "size": 16, "contentType": "text/plain"}],
            }


def test_avatar_upload_failure_restores_trigger_and_clears_file_list():
    invalid_files = (
        {"name": "avatar.png", "status": "error"},
        {
            "uid": "oversized-avatar",
            "name": "avatar.png",
            "status": "done",
            "type": "image/png",
            "size": 2 * 1024 * 1024,
            "thumbUrl": "data:image/png;base64,cHJldmlldw==",
        },
    )

    with TestClient(create_app({"TESTING": True})) as client:
        for invalid_file in invalid_files:
            response = client.post(
                "/_dash-update-component",
                json={
                    "output": "..upload-avatar-card.children...upload-avatar-card.fileList..",
                    "outputs": [
                        {"id": "upload-avatar-card", "property": "children"},
                        {"id": "upload-avatar-card", "property": "fileList"},
                    ],
                    "changedPropIds": ["upload-avatar-card.changedFile"],
                    "inputs": [
                        {"id": "upload-avatar-card", "property": "changedFile", "value": invalid_file},
                        {"id": "upload-avatar-card-delete-button", "property": "n_clicks", "value": None},
                    ],
                    "state": [],
                },
            )

            assert response.status_code == 200
            state = response.json()["response"]["upload-avatar-card"]
            assert state["fileList"] == []
            assert state["children"]["props"]["children"][0]["props"]["icon"] == "plus-outlined"
