from __future__ import annotations

import ast
import re
from pathlib import Path

from dash.development.base_component import Component

from docs.examples.data_display.tree import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_PATH = ROOT / "docs" / "data-display" / "tree.md"
TREE_FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "Tree.tsx"
DIRECTORY_FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "DirectoryTree.tsx"
NODE_FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "async" / "dataDisplay" / "TreeNode.tsx"
EXAMPLE_PATH = ROOT / "docs" / "examples" / "data_display" / "tree.py"
FUNCTION_DEFINITION = re.compile(r"dacfuncs\.(?P<reference>\w+\.[\w.]+)\s*=")

OFFICIAL_DEMO_IDS = {
    "tree-basic",
    "tree-controlled",
    "tree-draggable",
    "tree-async",
    "tree-search",
    "tree-line",
    "tree-icon",
    "tree-directory",
    "tree-switcher-icon",
    "tree-virtual",
    "tree-block-node",
    "tree-style-class",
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


def test_tree_examples_cover_official_sections_and_dash_state():
    demo_ids = _demo_ids()
    assert OFFICIAL_DEMO_IDS <= demo_ids
    assert "tree-dash-state" in demo_ids
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)


def test_tree_markdown_renders_every_demo_and_api():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")
    for demo_id in _demo_ids():
        assert f"<!-- demo:{demo_id} -->" in markdown
    assert "<!-- empty-demo -->" not in markdown
    assert "<!-- i18n:document.tree.block-1 -->" in markdown
    assert "<!-- i18n:document.tree.block-2 -->" in markdown
    assert "<!-- api:Tree,TreeNode,DirectoryTree -->" in markdown


def test_tree_runtime_normalizes_slots_and_dash_events():
    source = TREE_FRAGMENT_PATH.read_text(encoding="utf-8")
    for behavior in (
        "normalizeItemSlots(",
        "renderDashSlotAtPath(",
        "resolveAntdProps(",
        "sanitizeForDash(",
        "switcherLoadingIcon:",
        "onSelect:",
        "onCheck:",
        "onExpand:",
        "onLoad:",
        "onRightClick:",
        "onDrop:",
    ):
        assert behavior in source

    assert 'typeof resolvedSwitcherIcon === "function"' in source
    assert "renderDashSlotAtPath(resolvedSwitcherIcon(nodeProps)" in source

    directory_source = DIRECTORY_FRAGMENT_PATH.read_text(encoding="utf-8")
    assert "<AntdTree.DirectoryTree" in directory_source
    assert "useTreeProps(props)" in directory_source

    node_source = NODE_FRAGMENT_PATH.read_text(encoding="utf-8")
    assert "AntdTree.TreeNode" in node_source
    assert "props.nodeKey ?? props.key" in node_source
    assert "renderDashSlotAtPath" in node_source


def test_tree_dash_demos_include_real_callbacks():
    drag_demo = next(demo for demo in DEMOS if demo.id == "tree-draggable")
    async_demo = next(demo for demo in DEMOS if demo.id == "tree-async")
    state_demo = next(demo for demo in DEMOS if demo.id == "tree-dash-state")

    assert drag_demo.source == "dash"
    assert 'Output("tree-draggable", "treeData")' in drag_demo.python_callback
    assert "_move_tree_node" in drag_demo.python_source
    assert async_demo.source == "dash"
    assert async_demo.javascript_source == ""
    assert "loadData=True" in async_demo.python_source
    assert 'Input("tree-async", "loadedNode")' in async_demo.python_callback
    assert state_demo.source == "dash"
    assert 'Input("tree-state", "eventType")' in state_demo.python_callback


def test_tree_function_examples_only_show_referenced_javascript():
    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = {match.group("reference") for match in FUNCTION_DEFINITION.finditer(demo.javascript_source)}
        assert definitions == references, demo.id


def test_tree_load_data_publishes_json_safe_dash_state():
    source = TREE_FRAGMENT_PATH.read_text(encoding="utf-8")

    assert "loadDataProp" in source
    assert "loadedNode: sanitizeForDash(node)" in source
    assert "n_loads: (n_loads || 0) + 1" in source
