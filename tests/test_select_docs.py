from __future__ import annotations

import ast
from pathlib import Path

import pytest
from dash.development.base_component import Component

import dash_antd_components as dac
from docs.examples.data_entry.select import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_PATH = ROOT / "docs" / "data-entry" / "select.md"
FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "Select.tsx"
EXAMPLE_PATH = ROOT / "docs" / "examples" / "data_entry" / "select.py"

OFFICIAL_DEMO_IDS = {
    "select-basic",
    "select-search",
    "select-search-filter-option",
    "select-search-multi-field",
    "select-multiple",
    "select-size",
    "select-option-render",
    "select-search-sort",
    "select-tags",
    "select-optgroup",
    "select-coordinate",
    "select-label-in-value",
    "select-automatic-tokenization",
    "select-custom-tokenization",
    "select-users",
    "select-suffix",
    "select-custom-popup",
    "select-hide-selected",
    "select-variant",
    "select-custom-tag",
    "select-custom-label",
    "select-responsive",
    "select-big-data",
    "select-status",
    "select-placement",
    "select-max-count",
    "select-style-class",
}


def _demo_ids() -> set[str]:
    tree = ast.parse(EXAMPLE_PATH.read_text(encoding="utf-8"))
    return {
        call.args[0].value
        for call in ast.walk(tree)
        if isinstance(call, ast.Call)
        and isinstance(call.func, ast.Name)
        and call.func.id == "DemoSpec"
        and call.args
        and isinstance(call.args[0], ast.Constant)
        and isinstance(call.args[0].value, str)
    }


def test_select_examples_cover_current_official_sections_and_dash_state():
    demo_ids = _demo_ids()
    assert OFFICIAL_DEMO_IDS <= demo_ids
    assert "select-dash-state" in demo_ids


def test_select_markdown_renders_every_demo_and_api():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")
    for demo_id in _demo_ids():
        assert f"<!-- demo:{demo_id} -->" in markdown
    assert "<!-- api:Select -->" in markdown
    assert "<!-- empty-demo -->" not in markdown
    assert "<!-- i18n:document.select.block-1 -->" in markdown
    assert "<!-- i18n:document.select.block-2 -->" in markdown


def test_select_examples_construct_after_shared_props_are_integrated():
    required_props = {"labelRender", "placement", "size"}
    available_props = set(dac.Select()._prop_names)
    if not required_props <= available_props:
        pytest.skip("Select shared Props and generated Python bindings are not integrated yet")
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)


def test_select_fragment_normalizes_search_and_dash_events():
    source = FRAGMENT_PATH.read_text(encoding="utf-8")
    for behavior in (
        "normalizeOptions(resolvedOptions)",
        "resolveProp(",
        "sanitizeForDash(selectedOption)",
        "renderDashSlotAtPath",
        "showSearchConfig",
        "legacySearchConfig",
        "onSearch",
        "onSelect",
        "onDeselect",
        "onClear",
        "onOpenChange",
        "onPopupScroll",
    ):
        assert behavior in source
    assert "setProps?.({ open })" in source
    assert "labelRender" in source
    assert "optionLabelRender" not in source
    assert "labelRender={labelRender}" in source
    assert "const resolvedOptionRender = resolvedAntdProps.optionRender" in source
    assert "optionRender={optionRender}" in source
    assert "const resolvedTagRender = resolvedAntdProps.tagRender" in source
    assert "const tagRenderRef = useRef(resolvedTagRender)" in source
    assert "const tagRenderKeys = useRef(new Map<string, number>())" in source
    assert "const identity = `${typeof value}:${String(value)}`" in source
    assert '["tagRender", index]' in source
    assert "renderDashSlotAtPath(" in source
    assert 'tagRender={typeof resolvedTagRender === "function" ? tagRender : undefined}' in source


def test_select_function_examples_only_show_referenced_javascript():
    function_demos = [demo for demo in DEMOS if demo.javascript]
    assert function_demos
    for demo in function_demos:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        source = demo.javascript_source
        assert references
        assert all(f"dacfuncs.{reference} =" in source for reference in references)


def test_select_custom_tag_example_uses_tag_value_for_color():
    source = EXAMPLE_PATH.read_text(encoding="utf-8")
    tag_render = source.split("dacfuncs.select.tagRender =", 1)[1].split("dacfuncs.select.labelRender =", 1)[0]
    assert "React.createElement(" in tag_render
    assert "dac.Tag" in tag_render
    assert "color: props.value" in tag_render
    assert "closable: Boolean(props.closable)" in tag_render
    assert "props.label" in tag_render


def test_select_option_render_example_returns_react_elements():
    source = EXAMPLE_PATH.read_text(encoding="utf-8")
    option_render = source.split("dacfuncs.select.optionRender =", 1)[1].split("dacfuncs.select.tokenize =", 1)[0]
    assert "React.createElement(" in option_render
    assert "dac.Flex" in option_render
    assert "dac.Text" in option_render
    assert "data.emoji" in option_render
    assert 'data.label + " (" + data.desc + ")"' in option_render
