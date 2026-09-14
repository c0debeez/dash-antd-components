"""PDF AIO example: reusable IDs, callbacks, navigation, and complete source."""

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

    from docs.src.config import ASSETS_PATH
    from docs.src.layouts.extensions.pdf.aio import PDFReaderAIO

    app = Dash(__name__, assets_folder=str(ASSETS_PATH))
    app.layout = html.Div(
        [
            PDFReaderAIO(file=get_asset_url("documents/demo.pdf"), aio_id="first"),
            PDFReaderAIO(
                file=get_asset_url("documents/demo.pdf"),
                aio_id="second",
                readingMode="continuous",
            ),
        ]
    )
    assert app.server.test_client().get("/_dash-layout").status_code == 200
    return app, PDFReaderAIO


def find(component, name):
    id = getattr(component, "id", None)
    if isinstance(id, dict) and id.get("subcomponent") == name:
        return component
    children = getattr(component, "children", [])
    for child in children if isinstance(children, list) else [children]:
        result = find(child, name)
        if result is not None:
            return result
    return None


def test_aio_instances_and_defaults(example):
    app, aio = example
    first, second = app.layout.children
    assert find(first, "pdf").pages is None
    assert find(second, "pdf").pages == "all"
    assert find(first, "sidebar-document") is None
    assert find(second, "thumbnails") is None
    assert find(first, "pdf").id != find(second, "pdf").id
    assert aio.change_mode("continuous") == "all"
    assert aio.change_mode("single") is None
    assert find(first, "upload") is None
    assert find(first, "reset") is None
    assert find(first, "encrypted") is None
    assert find(first, "progress") is None
    with pytest.raises(ValueError):
        aio(readingMode="invalid")


def test_aio_customization_and_prefix(example):
    from dash import Dash, get_asset_url

    _, aio = example
    app = Dash(__name__, requests_pathname_prefix="/docs/")
    app.layout = aio(
        file=get_asset_url("documents/demo.pdf"),
        pdfProps={"renderTextLayer": False, "style": {"height": 500}},
        style={"maxWidth": 900},
    )
    assert find(app.layout, "pdf").file == "/docs/assets/documents/demo.pdf"
    assert not find(app.layout, "pdf").renderTextLayer
    assert find(app.layout, "pdf").style == {"height": 500, "backgroundColor": "var(--ant-color-bg-container)"}
    assert app.layout.style["maxWidth"] == 900


@pytest.mark.parametrize("instance", ["first", "second"])
def test_aio_pattern_navigation(example, instance):
    app, aio = example
    part = lambda name: aio.ids.part(instance, name)  # noqa: E731
    key = next(key for key in app.callback_map if key.endswith('"page"}.value..'))
    inputs = [
        ("previous", "n_clicks", 0),
        ("next", "n_clicks", 1),
        ("page", "value", 1),
        ("pdf", "pageNumber", 1),
        ("pdf", "file", "/assets/documents/demo.pdf"),
        ("pdf", "url", None),
    ]
    response = app.server.test_client().post(
        "/_dash-update-component",
        json={
            "output": key,
            "outputs": [{"id": part("pdf"), "property": "pageNumber"}, {"id": part("page"), "property": "value"}],
            "inputs": [{"id": part(name), "property": prop, "value": value} for name, prop, value in inputs],
            "state": [{"id": part("pdf"), "property": "numPages", "value": 4}],
            "changedPropIds": [json.dumps(part("next"), sort_keys=True, separators=(",", ":")) + ".n_clicks"],
        },
    )
    assert response.status_code == 200
    result = response.get_json()["response"]
    assert result[json.dumps(part("pdf"), sort_keys=True, separators=(",", ":"))]["pageNumber"] == 2
    assert instance in json.dumps(result)
    assert ("second" if instance == "first" else "first") not in json.dumps(result)


def test_aio_password_and_theme(example):
    _, aio = example
    assert not hasattr(aio, "progress")
    assert aio.render_settings("fit", 1) == (1, 90)
    assert aio.render_settings("1.5", 4) == (1.5, 0)
    assert aio.status(None, 1, None, {"reason": "need-password"}, "demo.pdf")[4] is False
    assert aio.status(None, 1, None, None, None)[4] is False
    assert aio.status(None, 1, None, None, "demo.pdf")[4] is True
    assert aio.status(4, 1, None, None, "demo.pdf")[4] is False
    for locale, text in [("en-US", "Incorrect password. Try again."), ("zh-CN", "密码错误，请重试。")]:
        style, message = aio.password_prompt({"reason": "incorrect-password"}, locale)
        assert style == {}
        assert message.content == text
        assert message.type == "error"
    assert aio.password_prompt(None, "en-US") == ({"display": "none"}, None)
    lang, style = aio.inherit({"fontFamily": "Arial", "colorBgContainer": "#141414"}, "en-US", "dark", {"height": 500})
    assert lang == "en-US"
    assert style["fontFamily"] == "Arial"
    assert style["colorScheme"] == "dark"
    assert style["height"] == 500
    assert style["backgroundColor"] == "#141414"
    _, style = aio.inherit({"colorBgContainer": "#ffffff"}, "en-US", "light", style)
    assert style["backgroundColor"] == "#ffffff"


def test_aio_assets(example):
    app, aio = example
    assert not hasattr(aio, "sidebar_source")
    for name in ("demo.pdf", "demo-encrypted.pdf"):
        response = app.server.test_client().get(f"/assets/documents/{name}")
        assert response.status_code == 200
        assert response.data.startswith(b"%PDF-")


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_complete_source_and_api(example, locale):
    import dash_pdf_components as dpc

    from docs.src.layouts.extensions.pdf.api import api_markdown
    from docs.src.layouts.extensions.pdf.layout import DEMOS
    from docs.src.utils.i18n import translate

    source = DEMOS[1].python_source_for(locale)
    assert "class PDFReaderAIO" in source
    assert "MATCH" in source
    for name in ("Document", "Page", "Outline", "Thumbnail"):
        assert f"dpc.{name}(" not in source
    assert "docs.src" not in source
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
assert len(module.app.callback_map) == 10
"""
    environment = {key: value for key, value in os.environ.items() if key != "REACT_VERSION"}
    result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, env=environment)  # noqa: S603
    assert result.returncode == 0, result.stderr
    markdown = api_markdown(locale)
    documented = set(re.findall(r"^\| `([^`]+)` \|", markdown, re.MULTILINE))
    assert set(dpc.PDF()._prop_names) <= documented
    for name in ("Thumbnail", "Outline"):
        assert f"### {name}\n" not in markdown
    for name in ("Document", "Page"):
        assert f"##### dpc.{name}\n" in markdown
    assert "Optional[NumberType]" in markdown
    assert translate("document.pdf.block-2", locale) == markdown
    assert "`uv add dash-pdf-components`" in translate("document.pdf.block-1", locale)


def test_pdf_demo_grid(example):
    from dash import html

    from docs.src.layouts.extensions.pdf.layout import DEMOS
    from docs.src.utils.renderer import _demo_grid

    grid = _demo_grid([(demo, html.Div()) for demo in DEMOS])
    assert grid.className == "grid grid-cols-1 items-start gap-5 md:grid-cols-2"
    assert len(grid.children) == 4


def test_pdf_callbacks_register_before_lazy_layout():
    script = """
from dash import Dash, html
from docs.src.callbacks.extensions.pdf import register_callbacks

app = Dash(__name__, suppress_callback_exceptions=True)
app.layout = html.Div()
register_callbacks(app)
assert app.server.test_client().get('/_dash-layout').status_code == 200
assert len(app.callback_map) == 15
assert not any('progress' in key for key in app.callback_map)
assert any('loading' in key for key in app.callback_map)

from docs.src.layouts.extensions.pdf.layout import advanced
app.layout = advanced()
assert app.server.test_client().get('/_dash-layout').status_code == 200
assert len(app.callback_map) == 15
"""
    environment = {key: value for key, value in os.environ.items() if key != "REACT_VERSION"}
    result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, env=environment)  # noqa: S603
    assert result.returncode == 0, result.stderr


def test_aio_clientside_navigation(example):
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is unavailable")
    from pathlib import Path

    from docs.src.layouts.extensions.pdf import aio

    scripts = re.findall(r'"""((?:async )?function\(.*?\n    })"""', Path(aio.__file__).read_text(), re.DOTALL)
    assert len(scripts) == 1
    script = f"""
const assert = require('node:assert/strict');
const updates = [];
const id = {{component: 'PDFReaderAIO', subcomponent: 'pdf', aio_id: 'second'}};
global.dash_clientside = {{no_update: 'none', set_props: (id, props) => updates.push([id, props]),
    callback_context: {{triggered: [{{prop_id: JSON.stringify({{...id, subcomponent: 'outline'}}) + '.itemClickData'}}]}}}};
const download = {scripts[0]};
global.location = {{href: 'http://localhost/'}};
global.fetch = async () => ({{ok: true, arrayBuffer: async () => Buffer.from('%PDF-file')}});
(async () => {{
    const result = await download(1, '/assets/documents/demo.pdf', {{fileName: 'document.pdf'}}, id);
    assert.equal(result.filename, 'demo.pdf');
    assert.equal(Buffer.from(result.content, 'base64').toString(), '%PDF-file');
    const upload = await download(1, 'data:application/pdf;base64,eA==', {{fileName: 'upload.pdf'}}, id);
    assert.equal(upload.filename, 'upload.pdf');
    global.fetch = async () => ({{ok: false, status: 403}});
    assert.equal(await download(1, '/missing.pdf', {{fileName: 'document.pdf'}}, id), 'none');
    assert.equal(updates.at(-1)[1].children.props.type, 'error');
}})().catch(error => {{ console.error(error); process.exitCode = 1; }});
"""
    subprocess.run([node, "-e", script], check=True, capture_output=True, text=True)  # noqa: S603


def test_generated_gallery_and_output_modes():
    from dash import Dash, html

    from docs.src.callbacks.extensions.pdf import register_callbacks
    from docs.src.layouts.extensions.pdf.aio import PDFReaderAIO
    from docs.src.layouts.extensions.pdf.gallery import MANIFEST, get_example
    from docs.src.layouts.extensions.pdf.layout import generated_gallery, generation_outputs

    app = Dash(__name__, suppress_callback_exceptions=True)
    app.layout = html.Div([generated_gallery(), generation_outputs()])
    register_callbacks(app)
    assert app.server.test_client().get("/_dash-layout").status_code == 200
    assert len(MANIFEST) == 75
    for item in MANIFEST:
        document, configuration = get_example(item["id"])
        assert document.to_plotly_json()["namespace"] == "dash_pdf_components"
        assert document.to_plotly_json()["type"] == "Document"
        assert set(configuration) == {"fonts", "emojiSource", "hyphenationCallback"}
    assert PDFReaderAIO.status(None, 1, None, None, None, False, None)[4] is False
    assert PDFReaderAIO.status(None, 1, None, None, None, True, None)[4] is True
    assert PDFReaderAIO.status(None, 1, None, None, None, False, "blob:result")[4] is True


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_generation_examples_export_complete_sources(locale):
    from docs.src.layouts.extensions.pdf.source import gallery_source, outputs_source

    for source in (gallery_source(locale), outputs_source(locale)):
        assert "docs.src" not in source
        assert "app = Dash(__name__)" in source
        compile(source, "pdf-generation-example.py", "exec")


def test_selected_generation_source(example):
    from docs.src.layouts.extensions.pdf.gallery import MANIFEST
    from docs.src.layouts.extensions.pdf.source import gallery_source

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

    from docs.src.callbacks.app import code_viewer
    from docs.src.layouts.extensions.pdf.source import gallery_source

    app = Dash(__name__)
    code_viewer.register_callbacks(app)
    callback = next(iter(app.callback_map.values()))["callback"].__wrapped__
    monkeypatch.setattr(
        code_viewer,
        "ctx",
        SimpleNamespace(
            triggered_id={"type": "usage-demo-more", "index": "pdf-generation"},
            triggered=[{"value": ["code"]}],
        ),
    )
    result = callback([["code"]], None, "zh-cn", ["playground-text"])
    assert result[0] is True
    assert result[2] == gallery_source("zh-cn", "playground-text")
    assert "生成PDF" in result[1]
    result = callback([["code"]], None, "zh-cn", ["playground-svg"])
    assert result[2] == gallery_source("zh-cn", "playground-svg")


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_full_pdf_api_and_guide_translations_match_public_components(locale):
    import inspect

    import dash_pdf_components as dpc

    from docs.src.layouts.extensions.pdf.api import api_markdown
    from docs.src.layouts.extensions.pdf.guide import usage_markdown
    from docs.src.layouts.extensions.pdf.primitives import COMPONENTS, PROPERTIES
    from docs.src.mcp import get_pdf_component
    from docs.src.utils.i18n import translate

    api = api_markdown(locale)
    guide = usage_markdown(locale)
    assert translate("document.pdf.block-1", locale) == guide
    assert translate("document.pdf.block-2", locale) == api
    assert "@react-pdf/renderer" in guide
    assert "https://github.com/wojtekmaj/react-pdf" in guide
    assert "https://mozilla.github.io/pdf.js/" in guide
    assert "window.dashPdfRendererComponentsFunctions" in guide
    assert "get_asset_url" in guide
    assert "autoGenerate=False" in guide
    assert set(COMPONENTS) == set(dpc.__all__) - {"PDF"}
    for name in COMPONENTS:
        section = api.split(f"##### dpc.{name}\n", 1)[1].split("##### dpc.", 1)[0]
        public_props = set(getattr(dpc, name)()._prop_names)
        for prop in public_props:
            assert f"| `{prop}` |" in section, (name, prop)
            assert PROPERTIES[prop][0] and PROPERTIES[prop][1]
            assert re.search(r"[\u3400-\u9fff]", PROPERTIES[prop][0])
            assert not re.search(r"[\u3400-\u9fff]", PROPERTIES[prop][1])
        mcp_props = {row["property"] for row in get_pdf_component(name, locale=locale)["props"]}
        assert mcp_props == public_props
    assert "**{'break': True}" in api
    assert "break" not in inspect.signature(dpc.View.__init__).parameters
    for block in re.findall(r"```python\n(.*?)```", guide, re.DOTALL):
        compile(block, "pdf-guide-example.py", "exec")
    if locale == "en-us":
        assert not re.search(r"[\u3400-\u9fff]", api + guide)
