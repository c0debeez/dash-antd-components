from __future__ import annotations

from typing import Any

from dash import Input, Output, State, html

import dash_antd_components as dac

from ..spec import DemoSpec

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

CHECKABLE_DATA = [
    {
        "title": "Node1",
        "value": "0-0",
        "key": "0-0",
        "children": [{"title": "Child Node1", "value": "0-0-0", "key": "0-0-0"}],
    },
    {
        "title": "Node2",
        "value": "0-1",
        "key": "0-1",
        "children": [{"title": f"Child Node{index + 3}", "value": f"0-1-{index}", "key": f"0-1-{index}"} for index in range(3)],
    },
]

TREE_SELECT_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.treeSelect = dacfuncs.treeSelect || {};

dacfuncs.treeSelect.semanticStyles = function (info) {
    if (info.props.size === "medium") {
        return {
            suffix: { color: "var(--ant-color-primary)" },
            popup: { item: { color: "var(--ant-color-primary-text)" } }
        };
    }
    return {};
};
"""


def basic():
    return dac.TreeSelect(
        value=None,
        treeData=TREE_DATA,
        showSearch=True,
        placeholder="请选择",
        allowClear=True,
        treeDefaultExpandAll=True,
        style={"width": "100%"},
    )


def multiple():
    return dac.TreeSelect(
        value=[],
        showSearch=True,
        multiple=True,
        treeData=TREE_DATA,
        treeDefaultExpandAll=True,
        allowClear=True,
        placeholder="请选择",
        style={"width": "100%"},
    )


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


def checkable():
    return dac.TreeSelect(
        value=["0-0-0"],
        treeData=CHECKABLE_DATA,
        treeCheckable=True,
        showCheckedStrategy="SHOW_PARENT",
        placeholder="请选择",
        style={"width": "100%"},
    )


def async_load():
    return dac.TreeSelect(
        id="tree-select-async",
        value=None,
        treeDataSimpleMode=True,
        treeData=[
            {"id": 1, "pId": 0, "value": "1", "title": "展开以加载"},
            {"id": 2, "pId": 0, "value": "2", "title": "展开以加载"},
            {"id": 3, "pId": 0, "value": "3", "title": "树节点", "isLeaf": True},
        ],
        loadData=True,
        loadedNode=None,
        placeholder="请选择",
        style={"width": "100%"},
    )


def tree_line():
    return dac.Flex(
        [
            dac.Switch(
                id="tree-select-show-icon",
                checked=False,
                checkedChildren="showIcon",
                unCheckedChildren="showIcon",
                style={"width": "fit-content"},
            ),
            dac.Switch(
                id="tree-select-show-line",
                checked=True,
                checkedChildren="treeLine",
                unCheckedChildren="treeLine",
                style={"width": "fit-content"},
            ),
            dac.Switch(
                id="tree-select-show-leaf",
                checked=False,
                checkedChildren="showLeafIcon",
                unCheckedChildren="showLeafIcon",
                style={"width": "fit-content"},
            ),
            dac.TreeSelect(
                id="tree-select-line-target",
                value=None,
                treeData=TREE_DATA,
                treeIcon=None,
                treeLine={"showLeafIcon": False},
                style={"width": 300, "maxWidth": "100%"},
            ),
        ],
        vertical=True,
        gap="small",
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


def variants():
    return dac.Flex(
        [
            dac.TreeSelect(value=None, placeholder="请选择", variant=variant, style={"width": "100%"})
            for variant in ("borderless", "filled", "outlined", "underlined")
        ],
        vertical=True,
        gap="medium",
        className="w-full",
    )


def status():
    return dac.Flex(
        [
            dac.TreeSelect(value=None, status="error", placeholder="错误", style={"width": "100%"}),
            dac.TreeSelect(
                value=[],
                status="warning",
                multiple=True,
                placeholder="警告（多选）",
                style={"width": "100%"},
            ),
        ],
        vertical=True,
        gap="medium",
        className="w-full",
    )


def max_count():
    return dac.TreeSelect(
        id="tree-select-max-count",
        value=["child1-1"],
        treeData=[
            {
                "title": f"Parent {parent}",
                "value": f"parent{parent}",
                "children": [{"title": f"Child {parent}-{child}", "value": f"child{parent}-{child}"} for child in (1, 2)],
            }
            for parent in (1, 2)
        ],
        multiple=True,
        treeCheckable=True,
        maxCount=3,
        showCheckedStrategy="SHOW_CHILD",
        suffixIcon=html.Span(["1 / 3", dac.Icon(icon="down-outlined")]),
        placeholder="请选择",
        style={"width": "100%"},
    )


def prefix_suffix():
    shared: dict[str, Any] = {
        "value": None,
        "showSearch": True,
        "treeData": TREE_DATA,
        "treeDefaultExpandAll": True,
        "allowClear": True,
        "placeholder": "请选择",
        "style": {"width": "100%"},
    }
    return dac.Flex(
        [
            dac.TreeSelect(**shared, suffixIcon=dac.Icon(icon="smile-outlined")),
            dac.TreeSelect(**shared, prefix="前缀"),
        ],
        vertical=True,
        gap="large",
        className="w-full",
    )


def semantic_style():
    shared: dict[str, Any] = {
        "value": None,
        "treeData": TREE_DATA,
        "classNames": {"root": "tree-select-semantic-root"},
        "style": {"width": 300, "maxWidth": "100%"},
    }
    return dac.Flex(
        [
            dac.TreeSelect(
                **shared,
                placeholder="对象",
                styles={
                    "input": {"fontSize": 16},
                    "suffix": {"color": "var(--ant-color-primary)"},
                    "popup": {"root": {"border": "1px solid var(--ant-color-primary)"}},
                },
            ),
            dac.TreeSelect(
                **shared,
                placeholder="函数",
                size="medium",
                styles={"function": "treeSelect.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="large",
    )


def dash_state():
    return dac.Flex(
        [
            dac.TreeSelect(
                id="tree-select-state",
                value=None,
                persistence=True,
                persisted_props=["value"],
                persistence_type="local",
                treeData=TREE_DATA,
                showSearch={"searchValue": ""},
                searchValue="",
                open=False,
                selectedValue=None,
                selectedNode=None,
                treeExpandedKeys=[],
                allowClear=True,
                treeDefaultExpandAll=True,
                placeholder="搜索并选择",
                style={"width": "100%"},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            id="tree-select-state-output", className="m-0 whitespace-pre-wrap", language="json", theme="system"
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
        className="w-full",
    )


ASYNC_CALLBACK = """@app.callback(
    Output("tree-select-async", "treeData"),
    Input("tree-select-async", "loadedNode"),
    State("tree-select-async", "treeData"),
    prevent_initial_call=True,
)
def append_tree_nodes(node, tree_data):
    if not node or node.get("isLeaf"):
        return tree_data
    parent_id = node.get("id")
    existing = {item.get("pId") for item in tree_data}
    if parent_id in existing:
        return tree_data
    return [
        *tree_data,
        {"id": f"{parent_id}-1", "pId": parent_id, "value": f"{parent_id}-1", "title": "展开以加载"},
        {"id": f"{parent_id}-2", "pId": parent_id, "value": f"{parent_id}-2", "title": "树节点", "isLeaf": True},
    ]
"""

LINE_CALLBACK = """@app.callback(
    Output("tree-select-line-target", "treeIcon"),
    Output("tree-select-line-target", "treeLine"),
    Input("tree-select-show-icon", "checked"),
    Input("tree-select-show-line", "checked"),
    Input("tree-select-show-leaf", "checked"),
)
def update_tree_line(show_icon, show_line, show_leaf_icon):
    return (dac.Icon(icon="file-outlined") if show_icon else None), ({"showLeafIcon": show_leaf_icon} if show_line else False)
"""

PLACEMENT_CALLBACK = """@app.callback(
    Output("tree-select-placement-target", "placement"),
    Input("tree-select-placement-control", "value"),
)
def update_tree_select_placement(placement):
    return placement
"""

MAX_COUNT_CALLBACK = """@app.callback(
    Output("tree-select-max-count", "suffixIcon"),
    Input("tree-select-max-count", "value"),
)
def update_tree_select_count(value):
    return html.Span([f"{len(value or [])} / 3", dac.Icon(icon="down-outlined")])
"""

STATE_CALLBACK = """@app.callback(
    Output("tree-select-state-output", "code"),
    Input("tree-select-state", "value"),
    Input("tree-select-state", "searchValue"),
    Input("tree-select-state", "selectedValue"),
    Input("tree-select-state", "treeExpandedKeys"),
    Input("tree-select-state", "value"),
    Input("tree-select-state", "searchValue"),
    Input("tree-select-state", "selectedValue"),
    Input("tree-select-state", "value"),
)
def show_tree_select_state(value, search, selected, expanded, changes, searches, selects, clears):
    return (
        f"value={value!r}, value={changes}\\n"
        f"searchValue={search!r}, searchValue={searches}\\n"
        f"selectedValue={selected!r}, selectedValue={selects}\\n"
        f"treeExpandedKeys={expanded!r}, value={clears}"
    )
"""

DEMOS = (
    DemoSpec("tree-select-basic", "tree-select", "基本", "最简单的树选择用法", basic),
    DemoSpec("tree-select-multiple", "tree-select", "多选", "支持从树形数据中选择多个值", multiple, wide=True),
    DemoSpec("tree-select-tree-data", "tree-select", "从数据直接生成", "使用 treeData 生成树结构", tree_data),
    DemoSpec("tree-select-checkable", "tree-select", "可勾选", "使用复选框选择并仅回填父节点", checkable),
    DemoSpec(
        "tree-select-async",
        "tree-select",
        "异步加载",
        "展开节点后通过 Dash 回调追加子节点",
        async_load,
        python_callback=ASYNC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "tree-select-tree-line",
        "tree-select",
        "线性样式",
        "同步切换节点图标、连接线和叶节点图标",
        tree_line,
        python_callback=LINE_CALLBACK,
    ),
    DemoSpec(
        "tree-select-placement",
        "tree-select",
        "弹出位置",
        "切换下拉菜单相对选择框的位置",
        placement,
        python_callback=PLACEMENT_CALLBACK,
    ),
    DemoSpec("tree-select-variant", "tree-select", "形态变体", "展示四种选择框形态", variants, wide=True),
    DemoSpec("tree-select-status", "tree-select", "自定义状态", "展示错误和警告校验状态", status),
    DemoSpec(
        "tree-select-max-count",
        "tree-select",
        "最大选中数量",
        "限制最多选择三项并同步显示当前数量",
        max_count,
        python_callback=MAX_COUNT_CALLBACK,
        wide=True,
    ),
    DemoSpec("tree-select-suffix", "tree-select", "前后缀", "自定义前缀和后缀图标", prefix_suffix, wide=True),
    DemoSpec(
        "tree-select-style-class",
        "tree-select",
        "自定义语义结构的样式和类",
        "通过 classNames 和 styles 对象或函数定制语义结构",
        semantic_style,
        javascript=TREE_SELECT_JS,
    ),
    DemoSpec(
        "tree-select-dash-state",
        "tree-select",
        "Dash 状态回调",
        "区分值、搜索、选中、展开和清除事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
        wide=True,
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("tree-select-async", "treeData"),
        Input("tree-select-async", "loadedNode"),
        State("tree-select-async", "treeData"),
        prevent_initial_call=True,
    )
    def append_tree_nodes(node, tree_data):
        if not node or node.get("isLeaf"):
            return tree_data
        parent_id = node.get("id")
        existing = {item.get("pId") for item in tree_data}
        if parent_id in existing:
            return tree_data
        return [
            *tree_data,
            {
                "id": f"{parent_id}-1",
                "pId": parent_id,
                "value": f"{parent_id}-1",
                "title": "展开以加载",
            },
            {
                "id": f"{parent_id}-2",
                "pId": parent_id,
                "value": f"{parent_id}-2",
                "title": "树节点",
                "isLeaf": True,
            },
        ]

    @app.callback(
        Output("tree-select-line-target", "treeIcon"),
        Output("tree-select-line-target", "treeLine"),
        inputs={
            "show_icon": Input("tree-select-show-icon", "checked"),
            "show_line": Input("tree-select-show-line", "checked"),
            "show_leaf_icon": Input("tree-select-show-leaf", "checked"),
        },
    )
    def update_tree_line(show_icon, show_line, show_leaf_icon):
        return (dac.Icon(icon="file-outlined") if show_icon else None), ({"showLeafIcon": show_leaf_icon} if show_line else False)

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
        inputs={
            "value": Input("tree-select-state", "value"),
            "search": Input("tree-select-state", "searchValue"),
            "selected": Input("tree-select-state", "selectedValue"),
            "expanded": Input("tree-select-state", "treeExpandedKeys"),
            "changes": Input("tree-select-state", "value"),
            "searches": Input("tree-select-state", "searchValue"),
            "selects": Input("tree-select-state", "selectedValue"),
            "clears": Input("tree-select-state", "value"),
        },
    )
    def show_tree_select_state(value, search, selected, expanded, changes, searches, selects, clears):
        return (
            f"value={value!r}, value={changes}\n"
            f"searchValue={search!r}, searchValue={searches}\n"
            f"selectedValue={selected!r}, selectedValue={selects}\n"
            f"treeExpandedKeys={expanded!r}, value={clears}"
        )
