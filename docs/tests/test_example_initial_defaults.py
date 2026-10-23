import ast
from pathlib import Path
from typing import Any

import pytest
from dash import Dash, Input, Output, html
from src.layouts.data_entry.cascader.layout import OPTIONS
from src.layouts.registry import DEMOS

import dash_antd_components as dac

LAYOUTS = Path(__file__).parents[1] / "src/layouts"


def test_empty_selection_uses_component_default():
    for path in LAYOUTS.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if not isinstance(node.func.value, ast.Name) or node.func.value.id != "dac":
                continue
            if node.func.attr not in {"Select", "TreeSelect", "Cascader", "CascaderPanel"}:
                continue
            assert not any(
                keyword.arg == "value" and isinstance(keyword.value, ast.Constant) and keyword.value.value is None
                for keyword in node.keywords
            ), (path, node.lineno)


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_displayed_code_uses_defaults_without_removing_meaningful_nulls(locale):
    for demo_id in ("select-dash-state", "tree-select-basic", "cascader-custom-trigger"):
        assert "value=None" not in DEMOS[demo_id].python_source_for(locale)
    assert "defaultCurrent=1" not in DEMOS["pagination-basic"].python_source_for(locale)
    assert "step=None" in (LAYOUTS / "data_entry/slider/layout.py").read_text(encoding="utf-8")
    assert "trigger=None" in (LAYOUTS / "layout/layout/layout.py").read_text(encoding="utf-8")
    # These output props opt into event publication; null is not a redundant initializer.
    assert "stepValue=None" in (LAYOUTS / "data_entry/input_number/layout.py").read_text(encoding="utf-8")


@pytest.mark.parametrize("component", ["Select", "TreeSelect", "Cascader", "CascaderPanel"])
def test_selection_without_initial_value_still_publishes_changes(dash_duo, component):
    options: dict[str, Any] = {"id": "selection"}
    if component == "TreeSelect":
        options["treeData"] = [{"value": "chosen", "title": "Choose me"}]
        selector = ".ant-select-tree-node-content-wrapper"
    elif component == "Select":
        options["options"] = [{"value": "chosen", "label": "Choose me"}]
        selector = ".ant-select-item-option"
    else:
        options["options"] = OPTIONS
        selector = ".ant-cascader-menu-item"
    app = Dash(__name__)
    app.layout = html.Div([getattr(dac, component)(**options), html.Pre(id="selection-result")])

    @app.callback(Output("selection-result", "children"), Input("selection", "value"))
    def show_value(value):
        return str(value)

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#selection-result", "None")
    if component != "CascaderPanel":
        trigger = ".ant-cascader" if component == "Cascader" else ".ant-select"
        dash_duo.wait_for_element(trigger, timeout=30).click()
    if component in {"Cascader", "CascaderPanel"}:
        dash_duo.wait_for_element(selector, timeout=30).click()
        dash_duo.wait_for_element(".ant-cascader-menu:nth-child(2) .ant-cascader-menu-item").click()
        dash_duo.wait_for_element(".ant-cascader-menu:nth-child(3) .ant-cascader-menu-item").click()
        expected = "['zhejiang', 'hangzhou', 'xihu']"
    else:
        dash_duo.wait_for_element(selector, timeout=30).click()
        expected = "chosen"
    dash_duo.wait_for_text_to_equal("#selection-result", expected)
    assert dash_duo.get_logs() == []
