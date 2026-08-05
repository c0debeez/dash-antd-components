from pathlib import Path

from docs.examples.data_display.popover import DEMOS, POPOVER_JS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_popover_markdown_tracks_official_examples_and_dash_state():
    markdown = (ROOT / "docs" / "data-display" / "popover.md").read_text(encoding="utf-8")
    expected_ids = [
        "popover-basic",
        "popover-trigger",
        "popover-placement",
        "popover-arrow",
        "popover-controlled",
        "popover-hover-click",
        "popover-semantic-style",
        "popover-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.popover.block-1 -->" in markdown
    assert "<!-- i18n:document.popover.block-2 -->" in markdown
    assert "<!-- api:Popover -->" in markdown


def test_popover_examples_preserve_official_behavior():
    by_id = {demo.id: demo for demo in DEMOS}

    trigger_source = by_id["popover-trigger"].python_source
    placement_source = by_id["popover-placement"].python_source
    arrow_source = by_id["popover-arrow"].python_source

    for trigger in ("hover", "focus", "click", "contextMenu"):
        assert f'trigger="{trigger}"' in trigger_source
    for placement in (
        "topLeft",
        "top",
        "topRight",
        "leftTop",
        "rightTop",
        "left",
        "right",
        "leftBottom",
        "rightBottom",
        "bottomLeft",
        "bottom",
        "bottomRight",
    ):
        assert f'"{placement}"' in placement_source
    assert "arrow=True" in arrow_source
    assert "arrow=False" in arrow_source
    assert 'arrow={"pointAtCenter": True}' in arrow_source


def test_popover_controlled_state_and_semantic_functions_are_focused():
    by_id = {demo.id: demo for demo in DEMOS}
    controlled_callback = by_id["popover-controlled"].python_callback
    state_callback = by_id["popover-dash-state"].python_callback
    javascript = by_id["popover-semantic-style"].javascript_source

    assert 'Output("popover-controlled", "open")' in controlled_callback
    assert 'Input("popover-controlled-close", "n_clicks")' in controlled_callback
    assert 'Input("popover-state", "open")' in state_callback
    assert "dacfuncs.popover.semanticClassNames" in javascript
    assert "dacfuncs.popover.semanticStyles" in javascript


def test_popover_fragment_maps_controlled_open_and_dash_slots():
    source = (ROOT / "src" / "components" / "fragments" / "Popover.tsx").read_text(encoding="utf-8")

    assert "title={renderDashSlot(title)}" in source
    assert "content={renderDashSlot(content)}" in source
    assert "open={open}" in source
    assert "onOpenChange={(nextOpen) => setProps?.({ open: nextOpen })}" in source
    assert "renderRefableChild(children)" in source


def test_popover_function_references_have_focused_page_definitions():
    references = {match.group("reference") for demo in DEMOS for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
    definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(POPOVER_JS)}

    assert references == {
        "popover.semanticClassNames",
        "popover.semanticStyles",
    }
    assert references <= definitions
    for demo in DEMOS:
        demo_references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        shown = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        assert shown == demo_references
