from pathlib import Path

from docs.examples.data_display.descriptions import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_descriptions_markdown_tracks_official_examples():
    markdown = (ROOT / "docs" / "data-display" / "descriptions.md").read_text(encoding="utf-8")
    expected_ids = [
        "descriptions-basic",
        "descriptions-bordered",
        "descriptions-size",
        "descriptions-responsive",
        "descriptions-vertical",
        "descriptions-vertical-bordered",
        "descriptions-filled",
        "descriptions-styles",
        "descriptions-style-class",
        "descriptions-rich-content",
        "descriptions-long-text",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.descriptions.block-1 -->" in markdown
    assert "<!-- i18n:document.descriptions.block-2 -->" in markdown
    assert "<!-- api:Descriptions -->" in markdown


def test_descriptions_examples_cover_current_api():
    by_id = {demo.id: demo for demo in DEMOS}

    assert "items=USER_ITEMS" in by_id["descriptions-basic"].python_source
    assert "bordered=True" in by_id["descriptions-bordered"].python_source
    assert 'size="large"' in by_id["descriptions-size"].python_source
    assert 'column={"xs": 1' in by_id["descriptions-responsive"].python_source
    assert '"span": {"xs": 1' in by_id["descriptions-responsive"].python_source
    assert 'layout="vertical"' in by_id["descriptions-vertical"].python_source
    assert '"span": "filled"' in by_id["descriptions-filled"].python_source
    assert '"styles": {' in by_id["descriptions-styles"].python_source
    assert 'styles={"function": "descriptions.semanticStyles"}' in by_id["descriptions-style-class"].python_source
    assert "dac.Badge" in by_id["descriptions-rich-content"].python_source


def test_descriptions_controlled_demos_include_callbacks():
    by_id = {demo.id: demo for demo in DEMOS}

    size_callback = by_id["descriptions-size"].python_callback
    assert 'Input("descriptions-size-control", "value")' in size_callback
    assert 'Output("descriptions-size-bordered", "size")' in size_callback
    assert 'Output("descriptions-size-plain", "size")' in size_callback

    style_callback = by_id["descriptions-styles"].python_callback
    assert 'Input("descriptions-border-control", "checked")' in style_callback
    assert 'Input("descriptions-layout-control", "value")' in style_callback
    assert 'Output("descriptions-item-styles", "bordered")' in style_callback
    assert 'Output("descriptions-root-styles", "layout")' in style_callback


def test_descriptions_fragment_resolves_functions_and_dash_slots():
    source = (ROOT / "src" / "components" / "fragments" / "Descriptions.tsx").read_text(encoding="utf-8")

    assert "resolveAntdProps(props as unknown as Record<string, unknown>)" in source
    assert 'normalizeItemSlots(items, ["label", "children"]' in source
    assert "title={renderDashSlot(title)}" in source
    assert "extra={renderDashSlot(extra)}" in source


def test_descriptions_controls_keep_intrinsic_width():
    by_id = {demo.id: demo for demo in DEMOS}

    assert 'style={"width": "fit-content"}' in by_id["descriptions-size"].python_source
    assert by_id["descriptions-styles"].python_source.count('style={"width": "fit-content"}') == 2


def test_descriptions_function_references_are_defined_by_their_demo_sources():
    references = {match.group("reference") for demo in DEMOS for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
    definitions = {match.group("reference") for demo in DEMOS for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}

    assert references == {"descriptions.semanticStyles"}
    assert references <= definitions
