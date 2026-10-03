import gzip
import json
import re
import shutil
import subprocess
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.testclient import TestClient
from src.callbacks.data_entry.select import BIG_DATA_CALLBACK_JS
from src.extensions.compression import DashCompressionMiddleware
from src.layouts.data_entry.select.layout import DEMOS as SELECT_DEMOS
from src.layouts.data_entry.select.layout import big_data
from src.layouts.extensions.pdf.gallery import RESOURCE_MAP, get_example
from src.utils.catalog import PAGES_BY_KEY
from src.utils.content_translation import ContentTranslator
from src.utils.i18n import CONTENT_EN, CONTENT_TRANSLATOR, localize_source
from src.utils.renderer import render_document_json

from src import create_app


def legacy_pattern(translations):
    alternatives = []
    for source in sorted(translations, key=len, reverse=True):
        prefix = r"(?<![\u3400-\u9fff])" if re.match(r"[\u3400-\u9fff]", source) else ""
        suffix = r"(?![\u3400-\u9fff])" if re.search(r"[\u3400-\u9fff]$", source) else ""
        alternatives.append(f"{prefix}{re.escape(source)}{suffix}")
    return re.compile("|".join(alternatives))


def test_content_translation_preserves_catalog_matches_and_chinese_boundaries():
    source = "\n".join(f"{key}\n({key})\n中{key}中\n" for key in CONTENT_EN)
    expected = legacy_pattern(CONTENT_EN).sub(lambda match: CONTENT_EN[match.group(0)], source)
    assert CONTENT_TRANSLATOR.replace(source) == expected
    assert localize_source(source, "zh-cn") == source


@pytest.mark.parametrize(
    "source",
    ["中文", "中文!汉", "x中文x", "汉中文汉", "foo 中文 foo", "foo+ foo foo+", "中文! 中文", ""],
)
def test_content_translation_longest_valid_match(source):
    translations = {"中文": "Chinese", "中文!": "long", "中文!汉": "longest", "中": "middle", "foo": "foo+", "foo+": ""}
    expected = legacy_pattern(translations).sub(lambda match: translations[match.group(0)], source)
    assert ContentTranslator(translations).replace(source) == expected


def test_dash_json_compression_preserves_content_and_payload_budgets():
    app = create_app({"TESTING": True})
    client = TestClient(app)
    for path in ("/_dash-layout", "/_dash-dependencies"):
        plain = client.get(path, headers={"Accept-Encoding": "identity"})
        with client.stream("GET", path, headers={"Accept-Encoding": "gzip"}) as response:
            compressed = b"".join(response.iter_raw())
            assert response.headers["Content-Encoding"] == "gzip"
            assert "Accept-Encoding" in response.headers["Vary"]
        assert gzip.decompress(compressed) == plain.content
        assert len(compressed) < len(plain.content) * 0.3
        assert len(plain.content) < 4_500_000

    response = client.get("/api/event-source-get", headers={"Accept-Encoding": "gzip"})
    assert "Content-Encoding" not in response.headers
    assert response.headers["Content-Type"].startswith("text/event-stream")
    assert "data:" in response.text


def test_callback_json_is_compressed_without_compressing_event_streams():
    app = FastAPI()
    app.add_middleware(DashCompressionMiddleware)

    @app.post("/_dash-update-component")
    def callback():
        return {"response": {"text": {"children": "example" * 1000}}}

    @app.get("/_dash-layout")
    def stream():
        return StreamingResponse(iter(["data: hello\n\n"]), media_type="text/event-stream")

    client = TestClient(app)
    response = client.post("/_dash-update-component", headers={"Accept-Encoding": "gzip"})
    assert response.headers["Content-Encoding"] == "gzip"
    assert response.json()["response"]["text"]["children"] == "example" * 1000
    response = client.get("/_dash-layout", headers={"Accept-Encoding": "gzip"})
    assert "Content-Encoding" not in response.headers
    assert response.text == "data: hello\n\n"


def test_vercel_asset_preparation_keeps_existing_urls_and_source_files(tmp_path):
    script = Path(__file__).resolve().parents[1] / "scripts/prepare_vercel.py"
    spec = spec_from_file_location("prepare_vercel", script)
    assert spec is not None and spec.loader is not None
    module = module_from_spec(spec)
    spec.loader.exec_module(module)

    assets = tmp_path / "src/assets"
    for relative, content in {
        "css/bundle.css": b"body{}",
        "official/image.png": b"image",
        "fonts/alibaba-sans.woff2": b"font",
    }.items():
        path = assets / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    count, size = module.prepare_assets(tmp_path)
    assert count == 3
    assert size == 15
    assert (tmp_path / "public/assets/official/image.png").read_bytes() == b"image"
    assert (assets / "fonts/alibaba-sans.woff2").read_bytes() == b"font"
    assert module.prepare_assets(tmp_path) == (count, size)


def test_pdf_svg_font_registration_does_not_scan_excluded_assets(monkeypatch):
    def unexpected_scan(*args, **kwargs):
        raise AssertionError("Runtime PDF font lookup must not scan CDN-only files")

    monkeypatch.setattr(Path, "glob", unexpected_scan)
    _, configuration = get_example("repository-svg-image")
    assert configuration["fonts"][-1] == {"family": "Roboto", "src": RESOURCE_MAP["/fonts/Roboto-Regular.ttf"]}


def test_vercel_asset_exclusions_match_the_cdn_build():
    root = Path(__file__).resolve().parents[1]
    config = json.loads((root / "vercel.json").read_text())
    assert config["functions"]["app.py"]["excludeFiles"] == "src/assets/official/**"
    assert "public/assets/" in (root / ".gitignore").read_text()


def test_select_big_data_keeps_all_options_out_of_the_page_response():
    create_app({"TESTING": True})
    assert big_data().options == []
    assert big_data().virtual is True
    for locale in ("zh-cn", "en-us"):
        assert len(render_document_json("select", locale, "/")) < 200_000
    demo = next(demo for demo in SELECT_DEMOS if demo.id == "select-big-data")
    assert "app.clientside_callback" in demo.python_source_for("en-us")
    node = shutil.which("node")
    assert node is not None
    result = subprocess.run(  # noqa: S603
        [
            node,
            "-e",
            """
const assert = require('node:assert/strict');
const source = require('node:fs').readFileSync(0, 'utf8');
global.dash_clientside = {no_update: 'NO_UPDATE'};
const callback = require('node:vm').runInThisContext(`(${source})`);
assert.equal(callback(null), 'NO_UPDATE');
const options = callback('select-big-data-control');
assert.equal(options.length, 100000);
for (const index of [0, 12345, 99999]) {
    assert.deepEqual(options[index], {label: `item-${index}`, value: index});
}
""",
        ],
        input=BIG_DATA_CALLBACK_JS,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_all_document_layouts_stay_below_vercel_payload_limit():
    create_app({"TESTING": True})
    for key in PAGES_BY_KEY:
        for locale in ("zh-cn", "en-us"):
            size = len(render_document_json(key, locale, "/"))
            assert size < 4_500_000, (key, locale, size)
