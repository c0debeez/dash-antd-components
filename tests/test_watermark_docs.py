import re
from pathlib import Path

import dash_antd_components as dac
from docs.examples.feedback.watermark import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]
FUNCTION_DEFINITION = re.compile(
    r"dacfuncs\.(?P<reference>[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+)"
    r"\s*=\s*(?:async\s+)?function\b"
)


def test_watermark_page_tracks_official_examples_and_dash_state():
    assert [demo.id for demo in DEMOS] == [
        "watermark-basic",
        "watermark-multiline",
        "watermark-image",
        "watermark-config",
        "watermark-modal-drawer",
        "watermark-dash-state",
    ]

    markdown = (ROOT / "docs/feedback/watermark.md").read_text(encoding="utf-8")
    assert [f"<!-- demo:{demo.id} -->" for demo in DEMOS] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.watermark.block-1 -->" in markdown
    assert "<!-- i18n:document.watermark.block-2 -->" in markdown
    assert "<!-- api:Watermark -->" in markdown


def test_watermark_examples_cover_official_configuration():
    for demo in DEMOS:
        demo.layout()

    by_id = {demo.id: demo for demo in DEMOS}
    multiline = by_id["watermark-multiline"].layout()
    image = by_id["watermark-image"].layout()
    overlay = by_id["watermark-modal-drawer"].layout()

    assert isinstance(multiline, dac.Watermark)
    assert multiline.content == ["Ant Design", "Happy Working"]
    assert image.width == 130
    assert image.height == 30
    assert image.content == "Ant Design"
    assert overlay.children[0].inherit is True
    assert overlay.children[1].inherit is False


def test_watermark_callbacks_expose_configuration_and_removal_state():
    by_id = {demo.id: demo for demo in DEMOS}
    config = by_id["watermark-config"]
    state = by_id["watermark-dash-state"]

    assert 'Output("watermark-config-preview", "content")' in config.python_callback
    assert 'Output("watermark-config-preview", "rotate")' in config.python_callback
    assert 'Output("watermark-config-preview", "gap")' in config.python_callback
    assert 'Input("watermark-state", "n_removes")' in state.python_callback
    assert config.source == "dash"
    assert state.source == "dash"


def test_watermark_function_sources_are_complete_and_focused():
    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = {match.group("reference") for match in FUNCTION_DEFINITION.finditer(demo.javascript_source)}
        assert references == set()
        assert definitions == references


def test_watermark_fragment_and_async_boundary_are_aligned():
    fragment = (ROOT / "src/components/fragments/Watermark.tsx").read_text(encoding="utf-8")
    core = (ROOT / "src/components/core/feedback/Watermark.tsx").read_text(encoding="utf-8")

    assert "resolveAntdProps(props" in fragment
    assert "onRemove" in fragment
    assert "n_removes" in fragment
    assert "renderDashSlot(children)" in fragment
    assert 'webpackChunkName: "async-feedback"' in core
    assert 'group="feedback"' in core
