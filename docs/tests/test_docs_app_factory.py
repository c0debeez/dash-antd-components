import shutil
import subprocess

import pytest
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
)
from src.utils.clientside_source import bundled_clientside_script
from src.utils.i18n import document_text, normalize_locale, translate

from src import create_app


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


def test_dash_dev_tools_are_enabled_only_when_requested(monkeypatch):
    monkeypatch.setenv("DASH_HOT_RELOAD", "false")
    monkeypatch.delenv("DOCS_DEV_TOOLS", raising=False)
    for enabled in (False, True):
        app = create_app({"TESTING": True, "DEV_TOOLS": enabled})
        assert app.state.dash._config()["ui"] is enabled

    monkeypatch.setenv("DOCS_DEV_TOOLS", "true")
    assert create_app({"TESTING": True}).state.dash._config()["ui"] is True


def test_devtools_plus_callback_metadata_serializes_running_components():
    with TestClient(create_app({"TESTING": True, "DEV_TOOLS": True})) as client:
        response = client.get("/_dash-devtools-plus/callbacks")

    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store, max-age=0"
    callback = next(item for item in response.json() if "message-update.children" in item.get("running", {}).get("running", {}))
    message = callback["running"]["running"]["message-update.children"]
    assert message["namespace"] == "dash_antd_components"
    assert message["type"] == "Message"

    with TestClient(create_app({"TESTING": True, "DEV_TOOLS": False})) as client:
        assert client.get("/_dash-devtools-plus/callbacks").status_code == 404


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


def test_clientside_scripts_are_bundled_and_registered():
    assert not (SOURCE_ROOT / "scripts").exists()
    app = create_app({"TESTING": True})
    callbacks = app.state.dash._callback_list
    expected = {
        "parseRoute": "route.data",
        "loadPdfOfficialExamples": "pdf-official-script-status.data",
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
            "table-drag-columns.js",
            "pdf-renderer.js",
        ):
            assert f"/assets/js/{filename}" not in index
            assert f"// {filename}\n" in bundle
            assert bundled_clientside_script(filename)
        assert "/assets/js/pdf-official-examples.js" not in index
        assert client.get("/assets/js/pdf-official-examples.js").status_code == 200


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
                {"id": "pdf-official-script-status", "property": "data", "value": "idle"},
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


def test_pdf_examples_wait_for_official_script():
    app = create_app({"TESTING": True})
    callback = next(item for item in app.state.dash._callback_list if "content.data-route-ready" in item["output"])
    outputs = [
        {"id": "content", "property": property_name} for property_name in ("children", "data-route-ready", "data-rendered-locale")
    ]

    def request(status, ready="overview", route=None):
        return {
            "output": callback["output"],
            "outputs": outputs,
            "changedPropIds": ["pdf-official-script-status.data"],
            "inputs": [
                {"id": "route", "property": "data", "value": route or {"kind": "component", "key": "pdf-examples"}},
                {"id": "locale", "property": "data", "value": "zh-cn"},
                {"id": "pdf-official-script-status", "property": "data", "value": status},
            ],
            "state": [
                {"id": "content", "property": "data-route-ready", "value": ready},
                {"id": "content", "property": "data-rendered-locale", "value": "zh-cn"},
            ],
        }

    with TestClient(app) as client:
        loading = client.post("/_dash-update-component", json=request("idle"))
        loaded = client.post("/_dash-update-component", json=request("ready", "pdf-loading"))
        error = client.post("/_dash-update-component", json=request("error", "pdf-loading"))
        standalone = client.post(
            "/_dash-update-component",
            json=request("idle", route={"kind": "example", "key": "pdf-generation"}),
        )

    for response in (loading, loaded, error, standalone):
        assert response.status_code == 200
    assert loading.json()["response"]["content"]["data-route-ready"] == "pdf-loading"
    assert loaded.json()["response"]["content"]["data-route-ready"] == "pdf-examples"
    assert error.json()["response"]["content"]["data-route-ready"] == "pdf-error"
    assert standalone.json()["response"]["content"]["data-route-ready"] == "pdf-loading"


def test_pdf_official_script_loader_is_route_scoped_and_deduplicated():
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is unavailable")

    script = r"""
const assert = require('node:assert/strict');
const scripts = [];
const noUpdate = {};
global.window = {dash_clientside: {no_update: noUpdate}};
global.document = {
    createElement: () => ({remove() {this.removed = true;}}),
    head: {appendChild: script => scripts.push(script)},
    querySelector: () => scripts.at(-1),
};
eval(process.argv[1]);
const load = window.dash_clientside.docs.loadPdfOfficialExamples;
const index = {base: '/docs/'};
(async () => {
    assert.equal(load({kind: 'component', key: 'button'}, index), noUpdate);
    assert.equal(scripts.length, 0);
    const first = load({kind: 'component', key: 'pdf-examples'}, index);
    const second = load({kind: 'example', key: 'pdf-generation'}, index);
    assert.equal(scripts.length, 1);
    assert.equal(scripts[0].src, '/docs/assets/js/pdf-official-examples.js');
    window.dashPdfComponentsFunctions = {official: {}};
    scripts[0].onload();
    assert.deepEqual(await Promise.all([first, second]), ['ready', 'ready']);
    assert.equal(await load({kind: 'component', key: 'pdf-examples'}, index), 'ready');
    assert.equal(scripts.length, 1);
    eval(process.argv[1]);
    const retryLoad = window.dash_clientside.docs.loadPdfOfficialExamples;
    delete window.dashPdfComponentsFunctions;
    const failed = retryLoad({kind: 'component', key: 'pdf-examples'}, index);
    scripts[1].onerror();
    assert.equal(await failed, 'error');
    assert.equal(scripts[1].removed, true);
    const retried = retryLoad({kind: 'component', key: 'pdf-examples'}, index);
    window.dashPdfComponentsFunctions = {official: {}};
    scripts[2].onload();
    assert.equal(await retried, 'ready');
    assert.equal(scripts.length, 3);
})().catch(error => {console.error(error); process.exitCode = 1;});
"""
    subprocess.run(  # noqa: S603
        [node, "-e", script, bundled_clientside_script("navigation.js")],
        check=True,
        capture_output=True,
        text=True,
    )


def test_sse_routes_are_registered_on_the_fastapi_app(monkeypatch):
    from src.api.services.sse import sse_event
    from src.api.views import infographic as infographic_view

    async def infographic_events(prompt):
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


def test_infographic_sse_rejects_unknown_demo_prompts():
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
    assert b"predefined prompts" in body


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
