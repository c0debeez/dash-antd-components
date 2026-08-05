from __future__ import annotations

import ast
from pathlib import Path

import pytest
from dash.development.base_component import Component

import dash_antd_components as dac
from docs.examples.data_entry.tree_select import DEMOS, TREE_SELECT_JS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_PATH = ROOT / "docs" / "data-entry" / "tree-select.md"
FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "TreeSelect.tsx"
NODE_FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "async" / "dataEntry" / "TreeSelectNode.tsx"
EXAMPLE_PATH = ROOT / "docs" / "examples" / "data_entry" / "tree_select.py"

OFFICIAL_DEMO_IDS = {
    "tree-select-basic",
    "tree-select-multiple",
    "tree-select-tree-data",
    "tree-select-checkable",
    "tree-select-async",
    "tree-select-tree-line",
    "tree-select-placement",
    "tree-select-variant",
    "tree-select-status",
    "tree-select-max-count",
    "tree-select-suffix",
    "tree-select-style-class",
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


def test_tree_select_examples_cover_official_sections_and_dash_state():
    demo_ids = _demo_ids()
    assert OFFICIAL_DEMO_IDS <= demo_ids
    assert "tree-select-dash-state" in demo_ids


def test_tree_select_markdown_renders_every_demo_and_api():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")
    for demo_id in _demo_ids():
        assert f"<!-- demo:{demo_id} -->" in markdown
    assert "<!-- api:TreeSelect,TreeSelectNode -->" in markdown
    assert "<!-- empty-demo -->" not in markdown
    assert "<!-- i18n:document.tree-select.block-1 -->" in markdown
    assert "<!-- i18n:document.tree-select.block-2 -->" in markdown


def test_tree_select_examples_construct_after_shared_props_are_integrated():
    required_props = {
        "loadedNode",
        "n_clears",
        "n_expands",
        "n_searches",
        "n_selects",
        "placement",
        "prefix",
        "searchValue",
        "selectedValue",
        "size",
        "suffixIcon",
        "variant",
    }
    available_props = set(dac.TreeSelect()._prop_names)
    if not required_props <= available_props:
        pytest.skip("TreeSelect shared Props and generated Python bindings are not integrated yet")
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)


def test_tree_select_runtime_normalizes_slots_and_dash_events():
    source = FRAGMENT_PATH.read_text(encoding="utf-8")
    for behavior in (
        "normalizeItemSlots(",
        "resolveProp(",
        "sanitizeForDash(",
        "showSearchConfig",
        "onSearch",
        "onSelect",
        "onClear",
        "onOpenChange",
        "onPopupScroll",
        "onTreeExpand",
        "loadData",
        '["title", "icon", "switcherIcon"]',
    ):
        assert behavior in source
    assert "setProps?.({ open })" in source

    node_source = NODE_FRAGMENT_PATH.read_text(encoding="utf-8")
    assert "key: props.nodeKey" in node_source
    assert "props.key" not in node_source
    assert "renderDashSlotAtPath" in node_source


def test_tree_select_function_examples_only_show_referenced_javascript():
    function_demos = [demo for demo in DEMOS if demo.javascript]
    assert function_demos
    for demo in function_demos:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        source = demo.javascript_source
        assert references
        assert all(f"dacfuncs.{reference} =" in source for reference in references)


def test_tree_select_function_references_have_page_definitions():
    references = {match.group("reference") for demo in DEMOS for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
    definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(TREE_SELECT_JS)}

    assert references == {
        "treeSelect.semanticStyles",
    }
    assert references <= definitions


def test_tree_select_async_loading_uses_a_dash_callback():
    demo = next(demo for demo in DEMOS if demo.id == "tree-select-async")

    assert demo.source == "dash"
    assert demo.javascript_source == ""
    assert "loadData=True" in demo.python_source
    assert 'Input("tree-select-async", "loadedNode")' in demo.python_callback


def test_tree_select_examples_use_serializable_tree_data_and_node_icons():
    source = EXAMPLE_PATH.read_text(encoding="utf-8")

    basic_source = source.split("def multiple():", 1)[0]
    assert "treeData=TREE_DATA" in basic_source
    assert "TreeSelectNode(" not in basic_source

    line_source = source.split("def tree_line():", 1)[1].split("def placement():", 1)[0]
    assert "treeIcon=None" in line_source
    assert 'style={"width": "fit-content"}' in line_source

    assert 'dac.Icon(icon="FileOutlined") if show_icon else None' in source
