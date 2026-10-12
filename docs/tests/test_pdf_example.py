"""Composed PDF reader controls, callbacks, navigation, and complete source."""

import json
import os
import re
import shutil
import subprocess
import sys

import pytest


@pytest.fixture(scope="module")
def example():
    from dash import Dash, get_asset_url, html

    from src.callbacks.extensions.pdf import register_reader_callbacks
    from src.config import ASSETS_PATH
    from src.layouts.extensions.pdf.reader import pdf_reader

    app = Dash(__name__, assets_folder=str(ASSETS_PATH))
    app.layout = html.Div(
        [
            pdf_reader(file=get_asset_url("documents/demo.pdf"), reader="first"),
            pdf_reader(
                file=get_asset_url("documents/demo.pdf"),
                reader="second",
            ),
        ]
    )
    register_reader_callbacks(app, "first")
    register_reader_callbacks(app, "second")
    assert app.server.test_client().get("/_dash-layout").status_code == 200
    return app


def find_id(component, target):
    if getattr(component, "id", None) == target:
        return component
    children = getattr(component, "children", [])
    for child in children if isinstance(children, list) else [children]:
        result = find_id(child, target)
        if result is not None:
            return result
    return None


def test_reader_instances_and_defaults(example):
    from src.layouts.extensions.pdf.reader import reader_id

    app = example
    first, second = app.layout.children
    first_pdf = find_id(first, reader_id("first", "document"))
    second_pdf = find_id(second, reader_id("second", "document"))
    assert first_pdf.pages is None
    assert second_pdf.pages is None
    assert first_pdf.id != second_pdf.id
    assert find_id(first, "pdf-example-reading-mode") is None


def test_reader_customization_and_prefix(example):
    from dash import Dash, get_asset_url

    from src.layouts.extensions.pdf.reader import pdf_reader, reader_id

    app = Dash(__name__, requests_pathname_prefix="/docs/")
    app.layout = pdf_reader(
        file=get_asset_url("documents/demo.pdf"),
        reader="custom",
        pdf_props={"pages": "all", "renderTextLayer": False, "style": {"height": 500}},
        style={"maxWidth": 900},
    )
    pdf = find_id(app.layout, reader_id("custom", "document"))
    assert pdf.file == "/docs/assets/documents/demo.pdf"
    assert not pdf.renderTextLayer
    assert pdf.pages == "all"
    assert pdf.style == {
        "height": 500,
        "backgroundColor": "var(--ant-color-bg-container)",
    }
    assert app.layout.style["maxWidth"] == 900


@pytest.mark.parametrize("instance", ["first", "second"])
def test_reader_navigation(example, instance):
    from src.layouts.extensions.pdf.reader import reader_id

    app = example
    part = lambda name: reader_id(instance, name)
    key = next(
        key
        for key in app.callback_map
        if reader_id(instance, "document") in key
        and key.endswith(f"...{reader_id(instance, 'page')}.value..")
    )
    inputs = [
        ("previous", "n_clicks", 0),
        ("next", "n_clicks", 1),
        ("page", "value", 1),
        ("document", "pageNumber", 1),
        ("document", "file", "/assets/documents/demo.pdf"),
        ("document", "url", None),
    ]
    response = app.server.test_client().post(
        "/_dash-update-component",
        json={
            "output": key,
            "outputs": [
                {"id": part("document"), "property": "pageNumber"},
                {"id": part("page"), "property": "value"},
            ],
            "inputs": [
                {"id": part(name), "property": prop, "value": value}
                for name, prop, value in inputs
            ],
            "state": [
                {"id": part("document"), "property": "numPages", "value": 4},
                {"id": part("document"), "property": "pages", "value": None},
            ],
            "changedPropIds": [part("next") + ".n_clicks"],
        },
    )
    assert response.status_code == 200
    result = response.get_json()["response"]
    assert result[part("document")]["pageNumber"] == 2
    assert instance in json.dumps(result)
    assert ("second" if instance == "first" else "first") not in json.dumps(result)


def test_continuous_scroll_does_not_write_page_number_back(example):
    from src.layouts.extensions.pdf.reader import reader_id

    app = example
    part = lambda name: reader_id("first", name)
    key = next(
        key
        for key in app.callback_map
        if part("document") in key and key.endswith(f"...{part('page')}.value..")
    )
    inputs = [
        ("previous", "n_clicks", 0),
        ("next", "n_clicks", 0),
        ("page", "value", 1),
        ("document", "pageNumber", 2),
        ("document", "file", "/assets/documents/demo.pdf"),
        ("document", "url", None),
    ]
    response = app.server.test_client().post(
        "/_dash-update-component",
        json={
            "output": key,
            "outputs": [
                {"id": part("document"), "property": "pageNumber"},
                {"id": part("page"), "property": "value"},
            ],
            "inputs": [
                {"id": part(name), "property": prop, "value": value}
                for name, prop, value in inputs
            ],
            "state": [
                {"id": part("document"), "property": "numPages", "value": 4},
                {"id": part("document"), "property": "pages", "value": "all"},
            ],
            "changedPropIds": [part("document") + ".pageNumber"],
        },
    )
    assert response.status_code == 200
    result = response.get_json()["response"]
    assert part("document") not in result
    assert result[part("page")]["value"] == 2


def test_reader_password_and_theme(example):
    from dash import no_update

    from src.callbacks.extensions.pdf import (
        inherit_reader_theme,
        password_prompt,
        reader_status,
        render_settings,
    )

    assert render_settings("fit", 1) == (1, 90)
    assert render_settings("1.5", 4) == (1.5, 0)
    assert (
        reader_status(None, 1, None, {"reason": "need-password"}, "demo.pdf")[4]
        is False
    )
    assert reader_status(None, 1, None, None, None)[4] is False
    assert reader_status(None, 1, None, None, "demo.pdf")[4] is True
    assert reader_status(4, 1, None, None, "demo.pdf")[4] is False
    for locale, text in [
        ("en-US", "Incorrect password. Try again."),
        ("zh-CN", "密码错误，请重试。"),
    ]:
        opened, reopen_style, message, password = password_prompt(
            {"reason": "incorrect-password"}, locale
        )
        assert opened is True
        assert reopen_style == {}
        assert message.content == text
        assert message.type == "error"
        assert password is None
        _, _, next_message, next_password = password_prompt(
            {"reason": "incorrect-password"}, locale
        )
        assert next_message.key != message.key
        assert next_password is None
    assert password_prompt(None, "en-US") == (
        False,
        {"display": "none"},
        None,
        no_update,
    )
    assert password_prompt({"reason": "need-password"}, "en-US") == (
        True,
        {},
        None,
        no_update,
    )
    assert password_prompt(
        {"reason": "need-password"}, "en-US", show_reopen=False
    ) == (True, {"display": "none"}, None, no_update)
    opened, reopen_style, message, password = password_prompt(
        {"reason": "incorrect-password"}, "en-US", show_reopen=False
    )
    assert opened is True
    assert reopen_style == {"display": "none"}
    assert message.type == "error"
    assert password is None
    lang, style = inherit_reader_theme(
        {"fontFamily": "Arial", "colorBgContainer": "#141414"},
        "en-US",
        "dark",
        {"height": 500},
    )
    assert lang == "en-US"
    assert style["fontFamily"] == "Arial"
    assert style["colorScheme"] == "dark"
    assert style["height"] == 500
    assert style["backgroundColor"] == "#141414"
    _, style = inherit_reader_theme(
        {"colorBgContainer": "#ffffff"}, "en-US", "light", style
    )
    assert style["backgroundColor"] == "#ffffff"


def test_reader_assets(example):
    app = example
    for name in ("demo.pdf", "demo-encrypted.pdf"):
        response = app.server.test_client().get(f"/assets/documents/{name}")
        assert response.status_code == 200
        assert response.data.startswith(b"%PDF-")


def test_advanced_example_keeps_reading_mode_outside_reader():
    from src.callbacks.extensions.pdf import change_reading_mode
    from src.layouts.extensions.pdf.layout import advanced
    from src.layouts.extensions.pdf.reader import reader_id

    layout = advanced()
    mode = find_id(layout, "pdf-example-reading-mode")
    assert mode.value == "continuous"
    assert mode.options == [
        {"label": "连续阅读", "value": "continuous"},
        {"label": "单页阅读", "value": "single"},
    ]
    assert find_id(layout, reader_id("advanced", "document")).pages == "all"
    assert change_reading_mode("continuous") == "all"
    assert change_reading_mode("single") is None


def test_closing_password_mask_resets_advanced_example(monkeypatch):
    from types import SimpleNamespace

    from src.callbacks.extensions import pdf as pdf_callbacks
    from src.layouts.extensions.pdf.reader import reader_id
    from src.layouts.extensions.pdf.source import advanced_source

    monkeypatch.setattr(pdf_callbacks, "get_asset_url", lambda path: f"/assets/{path}")
    config = {"fileName": "demo-encrypted.pdf"}
    for trigger in ("pdf-example-reset", reader_id("advanced", "password-prompt")):
        monkeypatch.setattr(pdf_callbacks, "ctx", SimpleNamespace(triggered_id=trigger))
        assert pdf_callbacks.change_example(None, 0, 1, 1, None, config) == (
            "/assets/documents/demo.pdf",
            {"fileName": "demo.pdf"},
        )

    assert (
        'Input(reader_id("advanced", "password-prompt"), "n_cancel")'
        in advanced_source("en-us")
    )


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_complete_source_and_api(example, locale):
    import dash_pdf_components as dpc

    from src.layouts.extensions.pdf.api import api_markdown, component_api_markdown
    from src.layouts.extensions.pdf.layout import DEMOS
    from src.utils.i18n import translate

    source = DEMOS[1].python_source_for(locale)
    assert "def pdf_reader(" in source
    assert "class PDFReaderAIO" not in source
    for name in ("Document", "Page", "Outline", "Thumbnail"):
        assert f"dpc.{name}(" not in source
    assert "from src." not in source
    assert "def advanced():" in source
    assert "def basic():" not in source
    assert "def render_only():" not in source
    assert "dac.Progress(" not in source
    assert "show_progress" not in source
    assert ("Upload PDF" if locale == "en-us" else "上传 PDF") in source
    compile(source, "advanced.py", "exec")
    script = f"""
import sys
from types import ModuleType
module = ModuleType('pdf_aio_demo')
module.__file__ = '/tmp/advanced.py'
sys.modules[module.__name__] = module
exec({source!r}, module.__dict__)
assert module.app.server.test_client().get('/_dash-layout').status_code == 200
assert any(
    item['id'] == 'pdf-advanced-password-prompt' and item['property'] == 'n_cancel'
    for callback in module.app.callback_map.values()
    for item in callback['inputs']
)
"""
    environment = {
        key: value for key, value in os.environ.items() if key != "REACT_VERSION"
    }
    result = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        env=environment,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    markdown = api_markdown(locale)
    documented = set(re.findall(r"^\| `([^`]+)` \|", markdown, re.MULTILINE))
    assert set(dpc.PDF()._prop_names) <= documented
    for name in ("Thumbnail", "Outline"):
        assert f"### {name}\n" not in markdown
    for name in ("Document", "Page"):
        assert f"## dpc.{name}\n" in markdown
        assert component_api_markdown(locale, name) in markdown
    assert "Optional[NumberType]" in markdown
    assert "`uv add dash-pdf-components`" in translate("document.pdf.block-1", locale)


def test_pdf_demo_grid(example):
    from dash import html

    from src.layouts.extensions.pdf.layout import DEMOS
    from src.utils.renderer import demo_grid

    grid = demo_grid([(demo, html.Div()) for demo in DEMOS])
    assert grid.className == "grid grid-cols-1 items-start gap-5 md:grid-cols-2"
    assert len(grid.children) == 4


def test_pdf_callbacks_register_before_lazy_layout():
    script = """
from dash import Dash, html
from src.callbacks.extensions.pdf import register_callbacks

app = Dash(__name__, suppress_callback_exceptions=True)
app.layout = html.Div()
register_callbacks(app)
assert app.server.test_client().get('/_dash-layout').status_code == 200
assert len(app.callback_map) == 25
assert not any('progress' in key for key in app.callback_map)
assert any('loading' in key for key in app.callback_map)

from src.layouts.extensions.pdf.layout import advanced
app.layout = advanced()
assert app.server.test_client().get('/_dash-layout').status_code == 200
assert len(app.callback_map) == 25
"""
    environment = {
        key: value for key, value in os.environ.items() if key != "REACT_VERSION"
    }
    result = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        env=environment,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_reader_clientside_download(example):
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is unavailable")
    from src.layouts.extensions.pdf.reader import DOWNLOAD_CLIENTSIDE

    script = f"""
const assert = require('node:assert/strict');
const updates = [];
global.dash_clientside = {{no_update: 'none', set_props: (id, props) => updates.push([id, props])}};
const download = {DOWNLOAD_CLIENTSIDE};
global.location = {{href: 'http://localhost/'}};
global.fetch = async () => ({{ok: true, arrayBuffer: async () => Buffer.from('%PDF-file')}});
(async () => {{
    const result = await download(1, '/assets/documents/demo.pdf', {{fileName: 'document.pdf'}}, 'message');
    assert.equal(result.filename, 'demo.pdf');
    assert.equal(Buffer.from(result.content, 'base64').toString(), '%PDF-file');
    const upload = await download(1, 'data:application/pdf;base64,eA==', {{fileName: 'upload.pdf'}}, 'message');
    assert.equal(upload.filename, 'upload.pdf');
    global.fetch = async () => ({{ok: false, status: 403}});
    assert.equal(await download(1, '/missing.pdf', {{fileName: 'document.pdf'}}, 'message'), 'none');
    assert.equal(updates.at(-1)[1].children.props.type, 'error');
}})().catch(error => {{ console.error(error); process.exitCode = 1; }});
"""
    subprocess.run([node, "-e", script], check=True, capture_output=True, text=True)


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_generation_examples_export_complete_sources(locale):
    from src.layouts.extensions.pdf.source import gallery_source, outputs_source

    for source in (gallery_source(locale), outputs_source(locale)):
        assert "from src." not in source
        assert "app = Dash(__name__)" in source
        compile(source, "pdf-generation-example.py", "exec")
    assert 'Output("pdf-direct-download", "href")' in outputs_source(locale)
    assert "Output('pdf-dcc-download', 'data')" in outputs_source(locale)
    assert 'Output("pdf-dcc-download-button", "disabled")' in outputs_source(locale)


def test_selected_generation_source(example):
    from src.layouts.extensions.pdf.gallery import MANIFEST
    from src.layouts.extensions.pdf.source import gallery_source

    sources = {}
    for item in MANIFEST:
        identifier = item["id"]
        source = gallery_source("zh-cn", identifier)
        compile(source, identifier + ".py", "exec")
        assert identifier + ".pdf" in source
        assert "class PDFReaderAIO" not in source
        assert "def generated_gallery" not in source
        assert "from examples.gallery" not in source
        assert "dpc.Document(" in source
        sources[identifier] = source
    assert sources["playground-svg"] != sources["playground-text"]


def test_generation_code_modal_uses_selection(example, monkeypatch):
    from types import SimpleNamespace

    from dash import Dash
    from src.callbacks.app import code_viewer
    from src.layouts.extensions.pdf.source import gallery_source
    from src.utils.example_source import format_python_example

    app = Dash(__name__)
    code_viewer.register_callbacks(app)
    callback = next(iter(app.callback_map.values()))["callback"].__wrapped__
    monkeypatch.setattr(
        code_viewer,
        "ctx",
        SimpleNamespace(
            triggered_id={"type": "demo-more", "index": "pdf-generation"},
        ),
    )
    result = callback(
        [1], None, ["code"], [{"type": "demo-more", "index": "pdf-generation"}],
        "zh-cn", ["playground-text"], None, None, None, None, None,
    )
    assert result[0] is True
    assert result[2] == format_python_example(gallery_source("zh-cn", "playground-text"))
    assert "生成PDF" in result[1]
    result = callback(
        [2], None, ["code"], [{"type": "demo-more", "index": "pdf-generation"}],
        "zh-cn", ["playground-svg"], None, None, None, None, None,
    )
    assert result[2] == format_python_example(gallery_source("zh-cn", "playground-svg"))


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_full_pdf_api_and_guide_translations_match_public_components(locale):
    import inspect

    import dash_pdf_components as dpc

    from src.layouts.extensions.pdf.api import api_markdown, component_api_markdown
    from src.layouts.extensions.pdf.guide import usage_markdown
    from src.layouts.extensions.pdf.primitives import COMPONENTS, PROPERTIES
    from src.mcp import get_pdf_component
    from src.utils.i18n import translate

    api = api_markdown(locale)
    guide = usage_markdown(locale)
    assert translate("document.pdf.block-1", locale) == guide
    assert "@react-pdf/renderer" in guide
    assert "https://github.com/wojtekmaj/react-pdf" in guide
    assert "https://mozilla.github.io/pdf.js/" in guide
    assert "window.dashPdfComponentsFunctions" in guide
    assert "get_asset_url" in guide
    assert "autoGenerate=False" in guide
    assert set(COMPONENTS) == set(dpc.__all__) - {"PDF"}
    for name in COMPONENTS:
        section = component_api_markdown(locale, name)
        assert section in api
        public_props = set(getattr(dpc, name)()._prop_names)
        for prop in public_props:
            assert f"| `{prop}` |" in section, (name, prop)
            assert PROPERTIES[prop][0] and PROPERTIES[prop][1]
            assert re.search(r"[\u3400-\u9fff]", PROPERTIES[prop][0])
            assert not re.search(r"[\u3400-\u9fff]", PROPERTIES[prop][1])
        mcp_props = {
            row["property"] for row in get_pdf_component(name, locale=locale)["props"]
        }
        assert mcp_props == public_props
    assert "**{'break': True}" in api
    assert "break" not in inspect.signature(dpc.View.__init__).parameters
    for block in re.findall(r"```python\n(.*?)```", guide, re.DOTALL):
        compile(block, "pdf-guide-example.py", "exec")
    if locale == "en-us":
        assert not re.search(r"[\u3400-\u9fff]", api + guide)
