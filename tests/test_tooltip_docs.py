import re
from pathlib import Path

from docs.examples.data_display.tooltip import DEMOS, PLACEMENTS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]
FUNCTION_DEFINITION = re.compile(r"dacfuncs\.(?P<reference>\w+\.[\w.]+)\s*=")


def test_tooltip_markdown_tracks_official_examples_and_dash_state():
    markdown = (ROOT / "docs/data-display/tooltip.md").read_text(encoding="utf-8")
    expected_ids = [
        "tooltip-basic",
        "tooltip-unique",
        "tooltip-placement",
        "tooltip-arrow",
        "tooltip-auto-adjust",
        "tooltip-colorful",
        "tooltip-disabled",
        "tooltip-custom-child",
        "tooltip-style-class",
        "tooltip-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.tooltip.block-1 -->" in markdown
    assert "<!-- i18n:document.tooltip.block-2 -->" in markdown
    assert "<!-- api:Tooltip -->" in markdown


def test_tooltip_examples_cover_current_official_api():
    by_id = {demo.id: demo for demo in DEMOS}

    for demo in DEMOS:
        demo.layout()

    placement_source = by_id["tooltip-placement"].python_source
    for placement in PLACEMENTS:
        assert f'"{placement}"' in placement_source
    assert 'tooltip={"unique": True}' in by_id["tooltip-unique"].python_source
    assert "arrow=True" in by_id["tooltip-arrow"].python_source
    assert "PRESET_COLORS" in by_id["tooltip-colorful"].python_source
    assert "title=None" in by_id["tooltip-disabled"].python_source
    assert "tabIndex=0" in by_id["tooltip-custom-child"].python_source


def test_tooltip_callbacks_and_semantic_function_are_focused():
    by_id = {demo.id: demo for demo in DEMOS}

    arrow_callback = by_id["tooltip-arrow"].python_callback
    disabled_callback = by_id["tooltip-disabled"].python_callback
    state_callback = by_id["tooltip-dash-state"].python_callback
    javascript = by_id["tooltip-style-class"].javascript_source

    assert 'Output("tooltip-arrow", "arrow")' in arrow_callback
    assert 'Output("tooltip-disabled", "title")' in disabled_callback
    assert 'Output("tooltip-state", "open")' in state_callback
    assert "dacfuncs.tooltip.semanticStyles" in javascript


def test_tooltip_function_examples_only_show_referenced_javascript():
    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = {match.group("reference") for match in FUNCTION_DEFINITION.finditer(demo.javascript_source)}
        assert definitions == references, demo.id


def test_tooltip_segmented_control_keeps_intrinsic_width():
    source = (ROOT / "docs/examples/data_display/tooltip.py").read_text(encoding="utf-8")

    assert 'id="tooltip-arrow-control"' in source
    assert 'style={"width": "fit-content"}' in source


def test_tooltip_fragment_maps_controlled_open_and_dash_slots():
    source = (ROOT / "src/components/fragments/Tooltip.tsx").read_text(encoding="utf-8")

    assert "resolveAntdProps" in source
    assert "title={renderDashSlot(title)}" in source
    assert "open={open}" in source
    assert "onOpenChange={(nextOpen) => setProps?.({ open: nextOpen })}" in source
    assert "renderRefableChild(children)" in source
