from __future__ import annotations

from dash import Input, Output, State, html

import dash_antd_components as dac

from ...spec import DemoSpec

TREE_DATA = [
    {
        "title": "parent 1",
        "key": "0-0",
        "children": [
            {
                "title": "parent 1-0",
                "key": "0-0-0",
                "children": [
                    {"title": "leaf", "key": "0-0-0-0"},
                    {"title": "leaf", "key": "0-0-0-1"},
                ],
            },
            {
                "title": "parent 1-1",
                "key": "0-0-1",
                "children": [{"title": "leaf", "key": "0-0-1-0"}],
            },
        ],
    }
]

CONTROLLED_DATA = [
    {
        "title": "0-0",
        "key": "0-0",
        "children": [
            {
                "title": "0-0-0",
                "key": "0-0-0",
                "children": [
                    {"title": "0-0-0-0", "key": "0-0-0-0"},
                    {"title": "0-0-0-1", "key": "0-0-0-1"},
                    {"title": "0-0-0-2", "key": "0-0-0-2"},
                ],
            },
            {"title": "0-0-1", "key": "0-0-1"},
            {"title": "0-0-2", "key": "0-0-2"},
        ],
    },
    {"title": "0-1", "key": "0-1"},
    {"title": "0-2", "key": "0-2"},
]

DRAG_DATA = [
    {
        "title": "0-0",
        "key": "0-0",
        "children": [
            {"title": "0-0-0", "key": "0-0-0"},
            {"title": "0-0-1", "key": "0-0-1"},
        ],
    },
    {
        "title": "0-1",
        "key": "0-1",
        "children": [{"title": "0-1-0", "key": "0-1-0"}],
    },
    {"title": "0-2", "key": "0-2"},
]


def basic():
    return dac.Tree(
        treeData=[
            {
                "title": "parent 1",
                "key": "0-0",
                "children": [
                    {
                        "title": "parent 1-0",
                        "key": "0-0-0",
                        "children": [
                            {"title": "leaf", "key": "0-0-0-0", "disableCheckbox": True},
                            {"title": "leaf", "key": "0-0-0-1", "disabled": True},
                        ],
                    },
                    {"title": "sss", "key": "0-0-1"},
                ],
            }
        ],
        checkable=True,
        defaultExpandedKeys=["0-0", "0-0-0"],
        defaultCheckedKeys=["0-0-0-0"],
        defaultSelectedKeys=["0-0-0-0"],
    )


def controlled():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Button("展开全部", id="tree-controlled-expand"),
                    dac.Button("清空状态", id="tree-controlled-clear"),
                ],
                gap="small",
            ),
            dac.Tree(
                id="tree-controlled",
                treeData=CONTROLLED_DATA,
                checkable=True,
                expandedKeys=["0-0"],
                selectedKeys=[],
                checkedKeys=[],
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "expandedKeys=['0-0']\nselectedKeys=[]\ncheckedKeys=[]",
                            id="tree-controlled-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def draggable():
    return dac.Flex(
        [
            dac.Tree(
                id="tree-draggable",
                treeData=DRAG_DATA,
                defaultExpandedKeys=["0-0", "0-1"],
                draggable=True,
                blockNode=True,
            ),
            html.Div(
                "拖动节点到其他节点内部或前后。",
                id="tree-draggable-output",
                className="text-[var(--ant-color-text-secondary)]",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def async_load():
    return dac.Flex(
        [
            dac.Tree(
                id="tree-async",
                treeData=[
                    {"title": "展开以加载", "key": "0"},
                    {"title": "展开以加载", "key": "1"},
                    {"title": "树节点", "key": "2", "isLeaf": True},
                ],
                loadData=True,
                loadedKeys=[],
            ),
            html.Div(
                "展开父节点以异步加载子节点。",
                id="tree-async-output",
                className="text-[var(--ant-color-text-secondary)]",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def searchable():
    return dac.Flex(
        [
            dac.Input(id="tree-search-input", placeholder="Search", allowClear=True),
            dac.Tree(
                id="tree-search",
                treeData=CONTROLLED_DATA,
                expandedKeys=[],
                autoExpandParent=True,
                filterTreeNode={"function": "tree.filterNode", "options": {"query": ""}},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def show_line():
    def node(key: str, title: str | html.Div = "leaf", **props):
        return {"key": key, "title": title, "icon": dac.Icon(icon="carry-out-outlined"), **props}

    tree_data = [
        node(
            "0-0",
            "parent 1",
            children=[
                node(
                    "0-0-0",
                    "parent 1-0",
                    children=[
                        node("0-0-0-0"),
                        node("0-0-0-1", html.Div([html.Div("multiple line title"), html.Div("multiple line title")])),
                        node("0-0-0-2"),
                    ],
                ),
                node("0-0-1", "parent 1-1", children=[node("0-0-1-0")]),
                node(
                    "0-0-2",
                    "parent 1-2",
                    children=[
                        node("0-0-2-0"),
                        node("0-0-2-1", switcherIcon=dac.Icon(icon="form-outlined")),
                    ],
                ),
            ],
        ),
        node(
            "0-1",
            "parent 2",
            children=[node("0-1-0", "parent 2-0", children=[node("0-1-0-0"), node("0-1-0-1")])],
        ),
    ]

    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Flex(
                        [
                            html.Label("showLine:", htmlFor="tree-line-enabled"),
                            dac.Switch(id="tree-line-enabled", checked=True),
                        ],
                        align="center",
                        gap="small",
                    ),
                    dac.Flex(
                        [
                            html.Label("showIcon:", htmlFor="tree-line-icon"),
                            dac.Switch(id="tree-line-icon", checked=False),
                        ],
                        align="center",
                        gap="small",
                    ),
                    dac.Flex(
                        [
                            html.Label("showLeafIcon:", htmlFor="tree-line-leaf"),
                            dac.Select(
                                id="tree-line-leaf",
                                value="true",
                                options=[
                                    {"label": "True", "value": "true"},
                                    {"label": "False", "value": "false"},
                                    {"label": "Custom icon", "value": "custom"},
                                ],
                                style={"minWidth": 120},
                            ),
                        ],
                        align="center",
                        gap="small",
                    ),
                ],
                vertical=True,
                gap="medium",
            ),
            dac.Tree(
                id="tree-line",
                treeData=tree_data,
                defaultExpandedKeys=["0-0-0"],
                showLine={"showLeafIcon": True},
                showIcon=False,
            ),
        ],
        vertical=True,
        gap="medium",
    )


def custom_icon():
    return dac.Tree(
        treeData=[
            {
                "title": "parent 1",
                "key": "0-0",
                "icon": dac.Icon(icon="smile-outlined"),
                "children": [
                    {
                        "title": "leaf",
                        "key": "0-0-0",
                        "icon": dac.Icon(icon="meh-outlined"),
                    },
                    {
                        "title": "leaf",
                        "key": "0-0-1",
                        "icon": {"function": "tree.selectedIcon"},
                    },
                ],
            }
        ],
        showIcon=True,
        defaultExpandAll=True,
        defaultSelectedKeys=["0-0-0"],
        switcherIcon=dac.Icon(icon="down-outlined"),
    )


def directory():
    return dac.DirectoryTree(
        treeData=[
            {
                "title": "parent 0",
                "key": "0-0",
                "children": [
                    {"title": "leaf 0-0", "key": "0-0-0", "isLeaf": True},
                    {"title": "leaf 0-1", "key": "0-0-1", "isLeaf": True},
                ],
            },
            {
                "title": "parent 1",
                "key": "0-1",
                "children": [
                    {"title": "leaf 1-0", "key": "0-1-0", "isLeaf": True},
                    {"title": "leaf 1-1", "key": "0-1-1", "isLeaf": True},
                ],
            },
        ],
        multiple=True,
        draggable=True,
        defaultExpandAll=True,
    )


def custom_switcher():
    return dac.Tree(
        treeData=[
            {
                "title": "parent 1",
                "key": "0-0",
                "children": [
                    {
                        "title": "parent 1-0",
                        "key": "0-0-0",
                        "children": [
                            {"title": "leaf", "key": "0-0-0-0"},
                            {"title": "leaf", "key": "0-0-0-1"},
                            {"title": "leaf", "key": "0-0-0-2"},
                        ],
                    },
                    {
                        "title": "parent 1-1",
                        "key": "0-0-1",
                        "children": [{"title": "leaf", "key": "0-0-1-0"}],
                    },
                    {
                        "title": "parent 1-2",
                        "key": "0-0-2",
                        "children": [
                            {"title": "leaf", "key": "0-0-2-0"},
                            {"title": "leaf", "key": "0-0-2-1"},
                        ],
                    },
                ],
            }
        ],
        defaultExpandedKeys=["0-0-0"],
        showLine=True,
        switcherIcon={"function": "tree.switcherIcon"},
    )


def virtual_scroll():
    return dac.Tree(
        treeData=[
            {
                "title": f"parent {parent}",
                "key": f"parent-{parent}",
                "children": [
                    {
                        "title": f"leaf {parent}-{child}",
                        "key": f"leaf-{parent}-{child}",
                    }
                    for child in range(10)
                ],
            }
            for parent in range(20)
        ],
        height=240,
        defaultExpandedKeys=["parent-0", "parent-1"],
        virtual=True,
    )


def nested_scroll_nodes(key="0", depth=0):
    return {
        "key": key,
        "title": key,
        **({"children": [nested_scroll_nodes(f"{key}-{index}", depth + 1) for index in range(4)]} if depth < 4 else {}),
    }


def scroll_to_nested():
    return dac.Flex(
        [
            dac.Button("定位到 0-3-3-3-3", id="tree-scroll-nested-button", style={"alignSelf": "flex-start"}),
            dac.Tree(
                id="tree-scroll-nested",
                treeData=[nested_scroll_nodes()],
                height=160,
                expandedKeys=[],
            ),
        ],
        vertical=True,
        align="stretch",
        gap="small",
    )


def block_node():
    return dac.Flex(
        [
            dac.Tree(treeData=CONTROLLED_DATA, defaultExpandAll=True, blockNode=False),
            dac.Tree(treeData=CONTROLLED_DATA, defaultExpandAll=True, blockNode=True),
        ],
        vertical=True,
        gap="large",
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Tree(
                treeData=TREE_DATA,
                defaultExpandAll=True,
                classNames={"root": "rounded border border-dashed border-[var(--ant-color-border)] p-2"},
                styles={"root": {"background": "var(--ant-color-fill-quaternary)"}},
            ),
            dac.Tree(
                treeData=TREE_DATA,
                defaultExpandAll=True,
                styles={
                    "root": {
                        "padding": "var(--ant-padding-sm)",
                        "borderRadius": "var(--ant-border-radius-lg)",
                        "border": "1px solid var(--ant-color-primary-border)",
                        "background": "var(--ant-color-primary-bg)",
                    }
                },
            ),
        ],
        vertical=True,
        gap="large",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Tree(
                id="tree-state",
                treeData=CONTROLLED_DATA,
                persistence=True,
                persisted_props=["selectedKeys", "checkedKeys", "expandedKeys"],
                persistence_type="local",
                checkable=True,
                expandedKeys=["0-0"],
                selectedKeys=[],
                checkedKeys=[],
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "selectedKeys=[]\ncheckedKeys=[]\nexpandedKeys=['0-0']\neventKey=None",
                            id="tree-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
    )


TREE_FILTER_NODE_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tree = dacfuncs.tree || {};

dacfuncs.tree.filterNode = function (node, options) {
    var query = String((options && options.query) || "").toLowerCase();
    return Boolean(query) && String(node.title || "").toLowerCase().includes(query);
};
"""

TREE_SELECTED_ICON_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tree = dacfuncs.tree || {};

dacfuncs.tree.selectedIcon = function (nodeProps) {
    return React.createElement(window.dash_antd_components.Icon, {
        icon: nodeProps.selected ? "frown-filled" : "frown-outlined"
    });
};
"""

TREE_SWITCHER_ICON_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tree = dacfuncs.tree || {};

dacfuncs.tree.switcherIcon = function (nodeProps) {
    return React.createElement(window.dash_antd_components.Icon, {
        icon: "down-outlined",
        style: {
            transform: nodeProps.expanded ? "rotate(0deg)" : "rotate(-90deg)",
            transition: "transform 0.3s"
        }
    });
};
"""


CONTROLLED_CALLBACK = """
from dash import ctx


@app.callback(
    Output("tree-controlled", "expandedKeys"),
    Output("tree-controlled", "selectedKeys"),
    Output("tree-controlled", "checkedKeys"),
    Input("tree-controlled-expand", "n_clicks"),
    Input("tree-controlled-clear", "n_clicks"),
    prevent_initial_call=True,
)
def control_tree(expand_clicks, clear_clicks):
    if ctx.triggered_id == "tree-controlled-expand":
        return ["0-0", "0-0-0"], ["0-0-0-1"], ["0-0-0-0"]
    return [], [], []


@app.callback(
    Output("tree-controlled-output", "code"),
    Input("tree-controlled", "expandedKeys"),
    Input("tree-controlled", "selectedKeys"),
    Input("tree-controlled", "checkedKeys"),
)
def show_controlled_tree(expanded, selected, checked):
    return f"expandedKeys={expanded!r}\\nselectedKeys={selected!r}\\ncheckedKeys={checked!r}"
"""


def take_tree_node(nodes, key):
    for index, node in enumerate(nodes):
        if node.get("key") == key:
            return nodes.pop(index)
        child = take_tree_node(node.get("children", []), key)
        if child is not None:
            return child
    return None


def insert_tree_node(nodes, target_key, drag_node, after, inside):
    for index, node in enumerate(nodes):
        if node.get("key") == target_key:
            if inside:
                node.setdefault("children", []).append(drag_node)
            else:
                nodes.insert(index + (1 if after else 0), drag_node)
            return True
        if insert_tree_node(node.get("children", []), target_key, drag_node, after, inside):
            return True
    return False


def clone_tree(nodes):
    return [
        {
            **node,
            **({"children": clone_tree(node["children"])} if "children" in node else {}),
        }
        for node in nodes
    ]


def move_tree_node(tree_data, drop_info, target_key):
    data = clone_tree(tree_data)
    drag_key = (drop_info.get("dragNode") or {}).get("key")
    if not drag_key or drag_key == target_key:
        return data
    drag_node = take_tree_node(data, drag_key)
    if drag_node is None:
        return data
    inside = not drop_info.get("dropToGap", False)
    after = (drop_info.get("dropPosition") or 0) > 0
    insert_tree_node(data, target_key, drag_node, after=after, inside=inside)
    return data


DRAG_CALLBACK = """
from dash import no_update


@app.callback(
    Output("tree-draggable", "treeData"),
    Output("tree-draggable-output", "children"),
    Input("tree-draggable", "dropInfo"),
    Input("tree-draggable", "eventKey"),
    State("tree-draggable", "treeData"),
    prevent_initial_call=True,
)
def reorder_tree(drop_info, target_key, tree_data):
    if not drop_info or target_key is None:
        return no_update, no_update
    updated = _move_tree_node(tree_data, drop_info, target_key)
    drag_key = (drop_info.get("dragNode") or {}).get("key")
    return updated, f"已将 {drag_key} 放置到 {target_key}"
"""

ASYNC_CALLBACK = """
from dash import no_update


@app.callback(
    Output("tree-async", "treeData"),
    Output("tree-async-output", "children"),
    Input("tree-async", "loadedNode"),
    State("tree-async", "treeData"),
    prevent_initial_call=True,
)
def append_async_nodes(node, tree_data):
    if not node or node.get("isLeaf"):
        return no_update, no_update
    loaded_key = str(node.get("key"))
    updated = [dict(node) for node in tree_data]
    for node in updated:
        if str(node.get("key")) == loaded_key and not node.get("children"):
            node["children"] = [
                {"title": "子节点", "key": f"{loaded_key}-0", "isLeaf": True},
                {"title": "子节点", "key": f"{loaded_key}-1", "isLeaf": True},
            ]
    return updated, f"已加载节点 {loaded_key}"
"""

SEARCH_CALLBACK = """
@app.callback(
    Output("tree-search", "filterTreeNode"),
    Output("tree-search", "expandedKeys"),
    Input("tree-search-input", "value"),
)
def search_tree(value):
    query = (value or "").lower()
    expanded = ["0-0", "0-0-0"] if query else []
    return {"function": "tree.filterNode", "options": {"query": query}}, expanded
"""

LINE_CALLBACK = """
@app.callback(
    Output("tree-line", "showLine"),
    Output("tree-line", "showIcon"),
    Input("tree-line-enabled", "checked"),
    Input("tree-line-leaf", "value"),
    Input("tree-line-icon", "checked"),
)
def update_tree_line(show_line, leaf_mode, show_icon):
    leaf_icon = dac.Icon(icon="check-outlined") if leaf_mode == "custom" else leaf_mode != "false"
    return ({"showLeafIcon": leaf_icon} if show_line else False), show_icon
"""

STATE_CALLBACK = """
@app.callback(
    Output("tree-state-output", "code"),
    Input("tree-state", "selectedKeys"),
    Input("tree-state", "checkedKeys"),
    Input("tree-state", "expandedKeys"),
    Input("tree-state", "eventKey"),
)
def show_tree_state(selected, checked, expanded, event_key):
    return (
        f"selectedKeys={selected!r}\\ncheckedKeys={checked!r}\\n"
        f"expandedKeys={expanded!r}\\neventKey={event_key!r}"
    )
"""

SCROLL_NESTED_CALLBACK = """
from dash import Input, Output, State

@app.callback(
    Output("tree-scroll-nested", "expandedKeys"),
    Output("tree-scroll-nested", "scrollTo"),
    Input("tree-scroll-nested-button", "n_clicks"),
    State("tree-scroll-nested", "expandedKeys"),
    prevent_initial_call=True,
)
def scroll_to_nested_node(clicks, expanded):
    key = "0-3-3-3-3"
    parts = key.split("-")
    ancestors = ["-".join(parts[:length]) for length in range(1, len(parts))]
    return list(dict.fromkeys([*(expanded or []), *ancestors])), {"key": key, "align": "top", "requestId": clicks}
"""


DEMOS = (
    DemoSpec("tree-basic", "tree", "基本", "展示可勾选、可选中、禁用和默认展开节点。", basic),
    DemoSpec(
        "tree-controlled",
        "tree",
        "受控操作示例",
        "同步控制展开、选中和勾选状态。",
        controlled,
        python_callback=CONTROLLED_CALLBACK,
    ),
    DemoSpec(
        "tree-draggable",
        "tree",
        "拖动示例",
        "将节点拖动到其他节点内部或前后，并同步更新 treeData。",
        draggable,
        python_callback=DRAG_CALLBACK,
    ),
    DemoSpec(
        "tree-async",
        "tree",
        "异步数据加载",
        "展开节点后通过 Dash 回调异步加载并补入子节点。",
        async_load,
        python_callback=ASYNC_CALLBACK,
    ),
    DemoSpec(
        "tree-search",
        "tree",
        "可搜索",
        "输入关键字后展开父节点并高亮匹配项。",
        searchable,
        javascript=TREE_FILTER_NODE_JS,
        python_callback=SEARCH_CALLBACK,
    ),
    DemoSpec(
        "tree-line",
        "tree",
        "连接线",
        "动态控制连接线、叶子图标和节点图标。",
        show_line,
        python_callback=LINE_CALLBACK,
    ),
    DemoSpec(
        "tree-icon",
        "tree",
        "自定义图标",
        "为不同节点设置自定义图标。",
        custom_icon,
        javascript=TREE_SELECTED_ICON_JS,
    ),
    DemoSpec(
        "tree-directory",
        "tree",
        "目录",
        "目录树支持多选、拖拽，并通过单击展开或折叠目录。",
        directory,
    ),
    DemoSpec(
        "tree-switcher-icon",
        "tree",
        "自定义展开/折叠图标",
        "使用命名浏览器函数渲染展开和折叠图标。",
        custom_switcher,
        javascript=TREE_SWITCHER_ICON_JS,
    ),
    DemoSpec(
        "tree-virtual",
        "tree",
        "虚拟滚动",
        "设置 height 后使用虚拟滚动展示大量节点。",
        virtual_scroll,
    ),
    DemoSpec(
        "tree-scroll-to-nested",
        "tree",
        "滚动到嵌套节点",
        "自动展开目标节点的祖先，再将目标滚入虚拟列表的可视区域。",
        scroll_to_nested,
        python_callback=SCROLL_NESTED_CALLBACK,
    ),
    DemoSpec("tree-block-node", "tree", "占据整行", "对比普通节点和占据整行的节点。", block_node),
    DemoSpec(
        "tree-style-class",
        "tree",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
    DemoSpec(
        "tree-dash-state",
        "tree",
        "Dash 状态回调",
        "同步选择、勾选和展开状态，并显示最近右键节点的 eventKey。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_controlled_callbacks(app):
    @app.callback(
        Output("tree-controlled", "expandedKeys"),
        Output("tree-controlled", "selectedKeys"),
        Output("tree-controlled", "checkedKeys"),
        Input("tree-controlled-expand", "n_clicks"),
        Input("tree-controlled-clear", "n_clicks"),
        prevent_initial_call=True,
    )
    def control_tree(expand_clicks, clear_clicks):
        from dash import ctx

        if ctx.triggered_id == "tree-controlled-expand":
            return ["0-0", "0-0-0"], ["0-0-0-1"], ["0-0-0-0"]
        return [], [], []

    @app.callback(
        Output("tree-controlled-output", "code"),
        inputs={
            "expanded": Input("tree-controlled", "expandedKeys"),
            "selected": Input("tree-controlled", "selectedKeys"),
            "checked": Input("tree-controlled", "checkedKeys"),
        },
    )
    def show_controlled_tree(expanded, selected, checked):
        return f"expandedKeys={expanded!r}\nselectedKeys={selected!r}\ncheckedKeys={checked!r}"


def register_drag_callback(app):
    @app.callback(
        Output("tree-draggable", "treeData"),
        Output("tree-draggable-output", "children"),
        prevent_initial_call=True,
        inputs={
            "drop_info": Input("tree-draggable", "dropInfo"),
            "target_key": Input("tree-draggable", "eventKey"),
            "tree_data": State("tree-draggable", "treeData"),
        },
    )
    def reorder_tree(drop_info, target_key, tree_data):
        from dash import no_update

        if not drop_info or target_key is None:
            return no_update, no_update
        updated = move_tree_node(tree_data, drop_info, target_key)
        drag_key = (drop_info.get("dragNode") or {}).get("key")
        return updated, f"已将 {drag_key} 放置到 {target_key}"


def register_async_callback(app):
    @app.callback(
        Output("tree-async", "treeData"),
        Output("tree-async-output", "children"),
        prevent_initial_call=True,
        inputs={
            "node": Input("tree-async", "loadedNode"),
            "tree_data": State("tree-async", "treeData"),
        },
    )
    def append_async_nodes(node, tree_data):
        from dash import no_update

        if not node or node.get("isLeaf"):
            return no_update, no_update
        loaded_key = str(node.get("key"))
        updated = [dict(node) for node in tree_data]
        for node in updated:
            if str(node.get("key")) == loaded_key and not node.get("children"):
                node["children"] = [
                    {"title": "子节点", "key": f"{loaded_key}-0", "isLeaf": True},
                    {"title": "子节点", "key": f"{loaded_key}-1", "isLeaf": True},
                ]
        return updated, f"已加载节点 {loaded_key}"


def register_search_callback(app):
    @app.callback(
        Output("tree-search", "filterTreeNode"),
        Output("tree-search", "expandedKeys"),
        Input("tree-search-input", "value"),
    )
    def search_tree(value):
        query = (value or "").lower()
        expanded = ["0-0", "0-0-0"] if query else []
        return {"function": "tree.filterNode", "options": {"query": query}}, expanded


def register_state_callback(app):
    @app.callback(
        Output("tree-state-output", "code"),
        inputs={
            "selected": Input("tree-state", "selectedKeys"),
            "checked": Input("tree-state", "checkedKeys"),
            "expanded": Input("tree-state", "expandedKeys"),
            "event_key": Input("tree-state", "eventKey"),
        },
    )
    def show_tree_state(selected, checked, expanded, event_key):
        return f"selectedKeys={selected!r}\ncheckedKeys={checked!r}\nexpandedKeys={expanded!r}\neventKey={event_key!r}"
