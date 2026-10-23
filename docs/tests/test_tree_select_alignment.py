import ast
import json
from pathlib import Path

import pytest
from dash import Dash, Input, Output, html, no_update
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait
from src.layouts.data_entry.tree_select.layout import DEMOS, TREE_DATA
from src.utils.i18n import catalog_messages, component_api_description

import dash_antd_components as dac


def test_official_examples_keep_unique_values_and_function_styles():
    values = []

    def collect(nodes):
        for node in nodes:
            values.append(node["value"])
            collect(node.get("children", []))

    collect(TREE_DATA)
    assert len(values) == len(set(values))
    assert len(TREE_DATA[0]["children"][0]["children"]) == 6
    assert len([demo for demo in DEMOS if demo.source == "antd"]) == 12
    semantic = next(demo for demo in DEMOS if demo.id == "tree-select-style-class")
    for locale in ("zh-cn", "en-us"):
        assert '"function": "treeSelect.semanticStyles"' in semantic.python_source_for(locale)
    assert "info.props.size" in semantic.javascript_source


def test_generated_api_matches_modern_tree_select_options():
    metadata = json.loads(Path(dac.__file__).with_name("metadata.json").read_text(encoding="utf-8"))
    props = next(component["props"] for component in metadata.values() if component["displayName"] == "TreeSelect")
    expected = {
        "allowClear",
        "defaultOpen",
        "defaultValue",
        "disabled",
        "fieldNames",
        "getPopupContainer",
        "labelInValue",
        "listHeight",
        "loadData",
        "maxCount",
        "maxTagCount",
        "maxTagPlaceholder",
        "maxTagTextLength",
        "multiple",
        "notFoundContent",
        "open",
        "placeholder",
        "placement",
        "prefix",
        "popupMatchSelectWidth",
        "popupRender",
        "showCheckedStrategy",
        "showSearch",
        "size",
        "status",
        "suffixIcon",
        "switcherIcon",
        "tagRender",
        "treeCheckable",
        "treeCheckStrictly",
        "treeData",
        "treeDataSimpleMode",
        "treeDefaultExpandAll",
        "treeDefaultExpandedKeys",
        "treeExpandAction",
        "treeExpandedKeys",
        "treeIcon",
        "treeLine",
        "treeLoadedKeys",
        "treeNodeLabelProp",
        "treeTitleRender",
        "value",
        "variant",
        "virtual",
        "classNames",
        "styles",
    }
    assert expected <= props.keys()
    assert props["treeIcon"]["type"]["name"] == "bool"
    search = next(member for member in props["showSearch"]["type"]["value"] if member["name"] == "shape")
    assert set(search["value"]) == {"autoClearSearchValue", "filterTreeNode", "searchValue", "treeNodeFilterProp", "onSearch"}
    assert {"filterTreeNode", "treeNodeFilterProp", "autoClearSearchValue", "dropdownRender", "showArrow"}.isdisjoint(props)


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_tree_select_api_descriptions_are_component_specific(locale):
    messages = catalog_messages(locale)
    for prop in ("children", "disabled", "debounce", "fieldNames", "maxCount", "showSearch", "open"):
        description = component_api_description("TreeSelect", prop, "missing", locale)
        assert description != "missing"
        assert not any(text in description for text in ("button", "按钮", "step items", "步骤", "filterOption", "Cascader"))
    doc = messages["document.tree-select.block-2"]
    assert 'showSearch={"searchValue": ...}' in doc
    assert "SHOW_PARENT" in doc
    assert "treeLoadedKeys" in doc
    assert "### treeData" in doc
    assert "filterTreeNode" in doc
    source = Path(dac.__file__).with_name("TreeSelect.py").read_text(encoding="utf-8")
    constructor = next(
        node for node in ast.walk(ast.parse(source)) if isinstance(node, ast.FunctionDef) and node.name == "__init__"
    )
    annotation = next(argument.annotation for argument in constructor.args.args if argument.arg == "switcherIcon")
    assert annotation is not None
    assert "FunctionPropsType" in ast.unparse(annotation)


def test_mapped_node_slots_switcher_and_default_multiple_search(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parent / "assets"))
    app.layout = html.Div(
        [
            dac.TreeSelect(
                id="mapped-tree",
                multiple=True,
                fieldNames={"label": "caption", "value": "code", "children": "nodes"},
                treeData=[
                    {
                        "code": "root",
                        "caption": html.B("Root", className="mapped-title"),
                        "nodes": [{"code": "leaf", "caption": html.B("Leaf", className="mapped-title")}],
                    }
                ],
                switcherIcon={"function": "testTreeSwitcher"},
                style={"width": 300},
            ),
            html.Pre(id="search-result"),
            html.Pre(id="selection-result"),
        ]
    )

    @app.callback(Output("search-result", "children"), Input("mapped-tree", "searchValue"))
    def show_search(value):
        return value or ""

    @app.callback(Output("selection-result", "children"), Input("mapped-tree", "value"))
    def show_selection(value):
        return json.dumps(value)

    dash_duo.start_server(app)
    dash_duo.wait_for_element(".ant-select", timeout=30).click()
    dash_duo.wait_for_text_to_equal(".mapped-title", "Root")
    dash_duo.wait_for_element(".test-tree-switcher").click()
    dash_duo.wait_for_element(".ant-select-tree-treenode .mapped-title")
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: any(element.text == "Leaf" for element in driver.find_elements(By.CSS_SELECTOR, ".mapped-title"))
    )
    for element in dash_duo.driver.find_elements(By.CSS_SELECTOR, ".mapped-title"):
        if element.text == "Leaf":
            element.click()
            break
    dash_duo.wait_for_text_to_equal("#selection-result", '["leaf"]')
    dash_duo.wait_for_element(".ant-select input").send_keys("missing")
    dash_duo.wait_for_text_to_equal("#search-result", "missing")
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_semantic_styles_example_uses_a_real_function(dash_duo, locale):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "src/assets"))
    demo = next(demo for demo in DEMOS if demo.id == "tree-select-style-class")
    app.layout = dac.ConfigProvider(demo.layout_for(locale))
    dash_duo.start_server(app)
    dash_duo.wait_for_element(".ant-select-suffix", timeout=30)
    suffixes = dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-select-suffix")
    assert len(suffixes) == 2
    assert "--ant-color-primary" in suffixes[0].get_attribute("style")
    assert "--ant-color-purple" in suffixes[1].get_attribute("style")
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("enabled", [True, False])
def test_async_loading_respects_enable_flag_and_publishes_loaded_keys(dash_duo, enabled):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.TreeSelect(
                id="async-tree",
                treeData=[{"key": "root", "value": "root", "title": "Root", "isLeaf": False}],
                loadData=enabled,
                treeLoadedKeys=[],
                style={"width": 300},
            ),
            html.Pre(id="loaded-result"),
        ]
    )

    @app.callback(Output("async-tree", "treeData"), Input("async-tree", "loadedNode"), prevent_initial_call=True)
    def append_children(node):
        if not node:
            return no_update
        return [
            {
                "key": "root",
                "value": "root",
                "title": "Root",
                "children": [{"key": "leaf", "value": "leaf", "title": "Loaded leaf", "isLeaf": True}],
            }
        ]

    @app.callback(Output("loaded-result", "children"), Input("async-tree", "treeLoadedKeys"), Input("async-tree", "loadedNode"))
    def show_loaded(keys, node):
        return json.dumps({"keys": keys, "requested": node is not None})

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#loaded-result", '{"keys": [], "requested": false}')
    dash_duo.wait_for_element(".ant-select", timeout=30).click()
    dash_duo.wait_for_element(".ant-select-tree-switcher").click()
    if enabled:
        dash_duo.wait_for_text_to_equal("#loaded-result", '{"keys": ["root"], "requested": true}')
        dash_duo.wait_for_element(".ant-select-tree-treenode:last-child .ant-select-tree-title")
        assert "Loaded leaf" in dash_duo.driver.find_element(By.CSS_SELECTOR, ".ant-select-dropdown").text
    else:
        WebDriverWait(dash_duo.driver, 10).until(
            ec.presence_of_element_located((By.CSS_SELECTOR, ".ant-select-tree-switcher_open"))
        )
        assert dash_duo.driver.find_element(By.ID, "loaded-result").text == '{"keys": [], "requested": false}'
    assert not dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-select-tree-switcher-loading-icon")
    assert dash_duo.get_logs() == []
