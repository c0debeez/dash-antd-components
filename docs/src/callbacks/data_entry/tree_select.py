"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import time
from uuid import uuid4

from dash import Input, Output, State, html

import dash_antd_components as dac

from ...utils.i18n import localize_component

TREE_DATA = [
    {
        "value": "parent 1",
        "title": "parent 1",
        "children": [
            {
                "value": "parent 1-0",
                "title": "parent 1-0",
                "children": [
                    {"value": "leaf1", "title": "leaf1"},
                    {"value": "leaf2", "title": "leaf2"},
                ],
            },
            {
                "value": "parent 1-1",
                "title": "parent 1-1",
                "children": [
                    {
                        "value": "leaf3",
                        "title": html.B("leaf3", style={"color": "#08c"}),
                    }
                ],
            },
        ],
    }
]


def tree_data():
    return dac.TreeSelect(
        value=None,
        treeData=[
            {
                "title": "Node1",
                "value": "0-0",
                "children": [
                    {"title": "Child Node1", "value": "0-0-1"},
                    {"title": "Child Node2", "value": "0-0-2"},
                ],
            },
            {"title": "Node2", "value": "0-1"},
        ],
        treeDefaultExpandAll=True,
        placeholder="请选择",
        style={"width": "100%"},
    )


def placement():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="tree-select-placement-control",
                value="topLeft",
                optionType="button",
                options=[{"label": value, "value": value} for value in ("topLeft", "topRight", "bottomLeft", "bottomRight")],
                style={"width": "fit-content"},
            ),
            dac.TreeSelect(
                id="tree-select-placement-target",
                value=None,
                treeData=TREE_DATA,
                placement="topLeft",
                popupMatchSelectWidth=False,
                placeholder="请选择",
                allowClear=True,
                treeDefaultExpandAll=True,
                styles={"popup": {"root": {"maxHeight": 400, "overflow": "auto", "minWidth": 300}}},
            ),
        ],
        vertical=True,
        gap="large",
    )


def register_callbacks(app):
    @app.callback(
        Output("tree-select-async", "treeData"),
        Input("tree-select-async", "loadedNode"),
        State("tree-select-async", "treeData"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def append_tree_nodes(node, tree_data, locale):
        if not node or node.get("isLeaf"):
            return tree_data
        parent_id = node.get("id", node.get("value"))
        existing = {item.get("pId") for item in tree_data}
        if parent_id in existing:
            return tree_data
        time.sleep(0.3)

        def make_tree_node(is_leaf=False):
            node_id = uuid4().hex[:6]
            return {
                "id": node_id,
                "pId": parent_id,
                "value": node_id,
                "title": localize_component("树节点" if is_leaf else "展开以加载", locale),
                "isLeaf": is_leaf,
            }

        return [
            *tree_data,
            make_tree_node(),
            make_tree_node(True),
            make_tree_node(True),
        ]

    @app.callback(
        Output("tree-select-line-target", "treeIcon"),
        Output("tree-select-line-target", "treeLine"),
        Output("tree-select-show-leaf", "disabled"),
        Input("tree-select-show-icon", "checked"),
        Input("tree-select-show-line", "checked"),
        Input("tree-select-show-leaf", "checked"),
    )
    def update_tree_line(show_icon, show_line, show_leaf_icon):
        return show_icon, ({"showLeafIcon": show_leaf_icon} if show_line else False), not show_line

    @app.callback(
        Output("tree-select-placement-target", "placement"),
        Input("tree-select-placement-control", "value"),
    )
    def update_tree_select_placement(placement):
        return placement

    @app.callback(Output("tree-select-max-count", "suffixIcon"), Input("tree-select-max-count", "value"))
    def update_tree_select_count(value):
        return html.Span([f"{len(value or [])} / 3", dac.Icon(icon="down-outlined")])

    @app.callback(
        Output("tree-select-state-output", "code"),
        Input("tree-select-state", "value"),
        Input("tree-select-state", "searchValue"),
        Input("tree-select-state", "selectedValue"),
        Input("tree-select-state", "treeExpandedKeys"),
    )
    def show_tree_select_state(value, search, selected, expanded):
        return f"value={value!r}\nsearchValue={search!r}\nselectedValue={selected!r}\ntreeExpandedKeys={expanded!r}"
