import re
from importlib.util import find_spec

import pytest
from dash import LocalSharedStorage, RedisSharedStorage
from fastapi import FastAPI
from fastapi.testclient import TestClient
from src.config import (
    ASSETS_PATH,
    DOCS_ROOT,
    FONT_SOURCE_PATH,
    GENERATED_PATH,
    LOCALE_PATH,
    MARKDOWN_PATH,
    SOURCE_ROOT,
    load_settings,
)
from src.utils.clientside_source import bundled_clientside_script
from src.utils.i18n import document_text, normalize_locale, translate

from src import create_app


@pytest.mark.parametrize(
    ("dev_tools", "vercel", "testing", "redis_url", "expected"),
    [
        (True, False, False, None, "redis://127.0.0.1:6379/0"),
        (False, False, False, None, None),
        (True, True, False, None, None),
        (True, False, True, None, None),
        (True, False, False, "", ""),
        (True, False, False, "rediss://redis.example.test:6379/0", "rediss://redis.example.test:6379/0"),
    ],
)
def test_redis_url_defaults_only_in_local_development(monkeypatch, dev_tools, vercel, testing, redis_url, expected):
    monkeypatch.setenv("VERCEL", "1" if vercel else "0")
    monkeypatch.delenv("REDIS_URL", raising=False)
    if redis_url is not None:
        monkeypatch.setenv("REDIS_URL", redis_url)
    settings = load_settings({"DEV_TOOLS": dev_tools, "TESTING": testing, "_env_file": None})
    assert settings.redis_url == expected


@pytest.mark.parametrize(
    ("redis_url", "testing", "expected"),
    [
        (None, False, LocalSharedStorage),
        ("redis://127.0.0.1:6379/0", True, LocalSharedStorage),
        ("redis://127.0.0.1:6379/0", False, RedisSharedStorage),
    ],
)
def test_docs_selects_dash_shared_storage(redis_url, testing, expected):
    app = create_app({"DEV_TOOLS": False, "REDIS_URL": redis_url, "TESTING": testing})
    storage = app.state.dash.shared_storage
    try:
        assert isinstance(storage, expected)
    finally:
        storage.close()


def test_create_app_configures_fastapi_integrations():
    app = create_app({"TESTING": True})

    assert isinstance(app, FastAPI)
    assert app.state.settings.testing is True
    assert app.state.dash.server is app
    assert app.state.socketio.async_mode == "asgi"
    assert app.state.asgi.app.other_asgi_app is app
    assert app.title == "OpenAPI Documentation"
    assert app.version == "v0.0.1"
    assert app.openapi_url is None


def test_docs_preserves_react_18_without_an_environment_override(monkeypatch):
    monkeypatch.delenv("REACT_VERSION", raising=False)
    with TestClient(create_app({"TESTING": True})) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert re.search(r"/dash/deps/react@18\.v[^/]+\.3\.1\.min\.js", response.text)
    assert re.search(r"/dash/deps/react-dom@18\.v[^/]+\.3\.1\.min\.js", response.text)
    assert "react@19." not in response.text


def test_dash_dev_tools_are_enabled_only_when_requested(monkeypatch):
    monkeypatch.setenv("DASH_HOT_RELOAD", "false")
    monkeypatch.delenv("DEV_TOOLS", raising=False)
    for enabled in (False, True):
        app = create_app({"TESTING": True, "DEV_TOOLS": enabled})
        assert app.state.dash._config()["ui"] is enabled

    monkeypatch.setenv("DEV_TOOLS", "true")
    assert create_app({"TESTING": True}).state.dash._config()["ui"] is True


def test_devtools_plus_callback_metadata_serializes_running_state():
    with TestClient(create_app({"TESTING": True, "DEV_TOOLS": True})) as client:
        response = client.get("/_dash-devtools-plus/callbacks")

    if find_spec("dash_devtools_plus") is None:
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
    else:
        assert response.status_code == 200
        assert response.headers["cache-control"] == "no-store, max-age=0"
        callback = next(item for item in response.json() if "content.data-route-ready" in (item["output"] or ""))
        assert callback["running"]["running"] == {
            "loading-bar.spinning": True,
            "document-placeholder.hidden": False,
            "content.hidden": True,
        }
        assert callback["running"]["runningOff"] == {
            "loading-bar.spinning": False,
            "document-placeholder.hidden": True,
            "content.hidden": False,
        }

    with TestClient(create_app({"TESTING": True, "DEV_TOOLS": False})) as client:
        response = client.get("/_dash-devtools-plus/callbacks")
        if find_spec("dash_devtools_plus") is None:
            assert response.headers["content-type"].startswith("text/html")
        else:
            assert response.status_code == 404


def test_callback_graph_shows_app_callbacks_without_disabling_examples():
    dash_app = create_app({"TESTING": True, "DEV_TOOLS": True}).state.dash
    visible = [callback for callback in dash_app._callback_list if not callback.get("hidden")]
    example = next(callback for callback in dash_app._callback_list if callback["output"] == "select-big-data-control.options")

    assert 0 < len(visible) < 50
    assert any("content.children" in callback["output"] for callback in visible)
    assert example["hidden"] is True
    assert example["output"] in dash_app.callback_map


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


def test_docs_lifespan_does_not_initialize_openai_client(monkeypatch):
    def fail(**config):
        raise AssertionError(f"OpenAI client should not be initialized: {config}")

    monkeypatch.setattr("openai.AsyncOpenAI", fail)
    app = create_app(
        {
            "TESTING": True,
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "https://openai.example/v1",
        }
    )

    with TestClient(app):
        assert not hasattr(app.state, "openai")


def test_docs_use_dedicated_markdown_root_and_bundled_component_resources(monkeypatch):
    monkeypatch.delenv("VERCEL", raising=False)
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


def test_clientside_scripts_are_bundled_and_registered():
    assert not (SOURCE_ROOT / "scripts").exists()
    app = create_app({"TESTING": True})
    callbacks = app.state.dash._callback_list
    expected = {
        "parseRoute": "route.data",
        "searchResults": "search-results.items",
        "syncBreadcrumb": "page-header.items",
        "updateAppearanceChrome": "direction-tooltip.title",
        "updateVirtualTableData": "table-virtual.dataSource",
        "populateVirtualListy": "listy-virtual-demo.items",
    }
    for function_name, output in expected.items():
        assert any(
            output in callback["output"]
            and callback.get("clientside_function") == {"namespace": "docs", "function_name": function_name}
            for callback in callbacks
        )

    with TestClient(app) as client:
        index = client.get("/").text
        bundle = client.get("/assets/js/bundle.js").text
        for filename in (
            "navigation.js",
            "table-virtual.js",
            "listy-virtual.js",
            "listy-drag-sorting.js",
            "table-drag-rows.js",
        ):
            assert f"/assets/js/{filename}" not in index
            assert f"// {filename}\n" in bundle
            assert bundled_clientside_script(filename)


def test_route_render_callback_returns_ready_state_and_document_content():
    app = create_app({"TESTING": True})
    callback = next(item for item in app.state.dash._callback_list if "content.data-route-ready" in item["output"])
    outputs = [
        {"id": "content", "property": property_name} for property_name in ("children", "data-route-ready", "data-rendered-locale")
    ]

    def request(route, previous_ready):
        return {
            "output": callback["output"],
            "outputs": outputs,
            "changedPropIds": ["route.data"],
            "inputs": [
                {"id": "route", "property": "data", "value": route},
                {"id": "locale", "property": "data", "value": "zh-cn"},
            ],
            "state": [
                {"id": "content", "property": "data-route-ready", "value": previous_ready},
                {"id": "content", "property": "data-rendered-locale", "value": "zh-cn"},
            ],
        }

    with TestClient(app) as client:
        overview = client.post("/_dash-update-component", json=request({"kind": "overview", "key": None}, "false"))
        component = client.post("/_dash-update-component", json=request({"kind": "component", "key": "button"}, "overview"))

    assert overview.status_code == 200
    assert overview.json()["response"]["content"]["data-route-ready"] == "overview"
    assert component.status_code == 200
    assert component.json()["response"]["content"]["data-route-ready"] == "button"
    assert component.json()["response"]["content"]["children"]


def test_sse_routes_are_registered_on_the_fastapi_app():
    app = create_app({"TESTING": True, "OPENAI_API_KEY": "test-key"})
    cases = (
        ("GET", "/api/event-source-get", None, "data: 主题".encode()),
        ("POST", "/api/event-source-post", {"message": "test"}, b"data: Topic: tes"),
        ("GET", "/markdown-sse?locale=en-us", None, b"data: # SSE streaming Markdown"),
        ("GET", "/markdown-syntax-sse?demo=link&locale=en-us", None, b"data: Learn more"),
    )

    with TestClient(app) as client:
        for method, path, payload, expected in cases:
            with client.stream(method, path, json=payload) as response:
                assert response.status_code == 200
                assert response.headers["Content-Type"] == "text/event-stream; charset=utf-8"
                assert response.headers["Cache-Control"] == "no-cache"
                assert response.headers["X-Accel-Buffering"] == "no"
                assert expected in next(response.iter_bytes())


def test_documentation_endpoints_are_registered_with_fastapi_routers():
    app = create_app({"TESTING": True})
    paths = set(app.openapi()["paths"])

    assert paths == {
        "/api/button-download",
        "/api/event-source-get",
        "/api/event-source-post",
        "/api/socketio/tasks",
        "/api/socketio/tasks/cancel",
        "/api/upload",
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
                    "state": [{"id": "locale", "property": "data", "value": "zh-cn"}],
                },
            )

            assert response.status_code == 200
            state = response.json()["response"]["upload-avatar-card"]
            assert state["fileList"] == []
            assert state["children"]["props"]["children"][0]["props"]["icon"] == "plus-outlined"
