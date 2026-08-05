from __future__ import annotations

from dash import Input, Output, State, html

import dash_antd_components as dac

from ..spec import DemoSpec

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
        [
            dac.TreeNode(
                [
                    dac.TreeNode(
                        [
                            dac.TreeNode("leaf", nodeKey="0-0-0-0"),
                            dac.TreeNode("leaf", nodeKey="0-0-0-1", disabled=True),
                        ],
                        title="parent 1-0",
                        nodeKey="0-0-0",
                    ),
                    dac.TreeNode("sss", nodeKey="0-0-1"),
                ],
                title="parent 1",
                nodeKey="0-0",
            )
        ],
        checkable=True,
        defaultExpandedKeys=["0-0-0"],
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
            dac.Prism(
                "expandedKeys=['0-0']\nselectedKeys=[]\ncheckedKeys=[]",
                id="tree-controlled-output",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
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
                loadedNode=None,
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
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Switch(id="tree-line-enabled", checked=True, checkedChildren="showLine"),
                    dac.Switch(id="tree-line-leaf", checked=True, checkedChildren="showLeafIcon"),
                    dac.Switch(id="tree-line-icon", checked=False, checkedChildren="showIcon"),
                ],
                gap="small",
                wrap=True,
            ),
            dac.Tree(
                id="tree-line",
                treeData=TREE_DATA,
                defaultExpandedKeys=["0-0", "0-0-0"],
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
                "icon": dac.Icon(icon="SmileOutlined"),
                "children": [
                    {
                        "title": "leaf",
                        "key": "0-0-0",
                        "icon": dac.Icon(icon="MehOutlined"),
                    },
                    {
                        "title": "leaf",
                        "key": "0-0-1",
                        "icon": dac.Icon(icon="FrownOutlined"),
                    },
                ],
            }
        ],
        showIcon=True,
        defaultExpandAll=True,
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
        defaultExpandAll=True,
        expandAction="doubleClick",
    )


def custom_switcher():
    return dac.Tree(
        treeData=[
            {
                "title": "parent",
                "key": "0",
                "children": [
                    {"title": "child 1", "key": "0-0"},
                    {"title": "child 2", "key": "0-1"},
                ],
            }
        ],
        defaultExpandAll=True,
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
                styles={"function": "tree.semanticStyles"},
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
            dac.Prism(
                "eventType=None\neventKey=None\nselectedKeys=[]\ncheckedKeys=[]\n"
                "expandedKeys=['0-0']\nn_selects=0\nn_checks=0\nn_expands=0\nn_right_clicks=0",
                id="tree-state-output",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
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

TREE_SWITCHER_ICON_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
var dac = window.dash_antd_components;
dacfuncs.tree = dacfuncs.tree || {};

dacfuncs.tree.switcherIcon = function (nodeProps) {
    return React.createElement(dac.Icon, {
        icon: nodeProps && nodeProps.expanded ? "MinusSquareOutlined" : "PlusSquareOutlined"
    });
};
"""

TREE_SEMANTIC_STYLES_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tree = dacfuncs.tree || {};

dacfuncs.tree.semanticStyles = function () {
    return {
        root: {
            padding: "var(--ant-padding-sm)",
            borderRadius: "var(--ant-border-radius-lg)",
            border: "1px solid var(--ant-color-primary-border)",
            background: "var(--ant-color-primary-bg)"
        }
    };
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


def _take_tree_node(nodes, key):
    for index, node in enumerate(nodes):
        if node.get("key") == key:
            return nodes.pop(index)
        child = _take_tree_node(node.get("children", []), key)
        if child is not None:
            return child
    return None


def _insert_tree_node(nodes, target_key, drag_node, after, inside):
    for index, node in enumerate(nodes):
        if node.get("key") == target_key:
            if inside:
                node.setdefault("children", []).append(drag_node)
            else:
                nodes.insert(index + (1 if after else 0), drag_node)
            return True
        if _insert_tree_node(node.get("children", []), target_key, drag_node, after, inside):
            return True
    return False


def _clone_tree(nodes):
    return [
        {
            **node,
            **({"children": _clone_tree(node["children"])} if "children" in node else {}),
        }
        for node in nodes
    ]


def _move_tree_node(tree_data, drop_info, target_key):
    data = _clone_tree(tree_data)
    drag_key = (drop_info.get("dragNode") or {}).get("key")
    if not drag_key or drag_key == target_key:
        return data
    drag_node = _take_tree_node(data, drag_key)
    if drag_node is None:
        return data
    inside = not drop_info.get("dropToGap", False)
    after = (drop_info.get("dropPosition") or 0) > 0
    _insert_tree_node(data, target_key, drag_node, after=after, inside=inside)
    return data


DRAG_CALLBACK = """
from dash import no_update


@app.callback(
    Output("tree-draggable", "treeData"),
    Output("tree-draggable-output", "children"),
    Input("tree-draggable", "n_drops"),
    State("tree-draggable", "dropInfo"),
    State("tree-draggable", "eventKey"),
    State("tree-draggable", "treeData"),
    prevent_initial_call=True,
)
def reorder_tree(n_drops, drop_info, target_key, tree_data):
    if not drop_info or target_key is None:
        return no_update, no_update
    updated = _move_tree_node(tree_data, drop_info, target_key)
    drag_key = (drop_info.get("dragNode") or {}).get("key")
    return updated, f"已将 {drag_key} 放置到 {target_key}，累计 {n_drops} 次"
"""

ASYNC_CALLBACK = """
from dash import no_update


@app.callback(
    Output("tree-async", "treeData"),
    Output("tree-async-output", "children"),
    Input("tree-async", "loadedNode"),
    State("tree-async", "n_loads"),
    State("tree-async", "treeData"),
    prevent_initial_call=True,
)
def append_async_nodes(node, n_loads, tree_data):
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
    return updated, f"已加载节点 {loaded_key}，累计加载 {n_loads} 次"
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
    Input("tree-line-leaf", "checked"),
    Input("tree-line-icon", "checked"),
)
def update_tree_line(show_line, show_leaf, show_icon):
    return ({"showLeafIcon": show_leaf} if show_line else False), show_icon
"""

STATE_CALLBACK = """
@app.callback(
    Output("tree-state-output", "code"),
    Input("tree-state", "eventType"),
    Input("tree-state", "eventKey"),
    Input("tree-state", "selectedKeys"),
    Input("tree-state", "checkedKeys"),
    Input("tree-state", "expandedKeys"),
    Input("tree-state", "n_selects"),
    Input("tree-state", "n_checks"),
    Input("tree-state", "n_expands"),
    Input("tree-state", "n_right_clicks"),
)
def show_tree_state(
    event_type,
    event_key,
    selected,
    checked,
    expanded,
    n_selects,
    n_checks,
    n_expands,
    n_right_clicks,
):
    return (
        f"eventType={event_type!r}\\neventKey={event_key!r}\\nselectedKeys={selected!r}\\n"
        f"checkedKeys={checked!r}\\nexpandedKeys={expanded!r}\\nn_selects={n_selects}\\n"
        f"n_checks={n_checks}\\nn_expands={n_expands}\\nn_right_clicks={n_right_clicks}"
    )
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
        source="dash",
    ),
    DemoSpec(
        "tree-async",
        "tree",
        "异步数据加载",
        "展开节点后通过 Dash 回调异步加载并补入子节点。",
        async_load,
        python_callback=ASYNC_CALLBACK,
        source="dash",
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
    DemoSpec("tree-icon", "tree", "自定义图标", "为不同节点设置自定义图标。", custom_icon),
    DemoSpec(
        "tree-directory",
        "tree",
        "目录",
        "目录树支持多选，并通过双击展开目录。",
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
    DemoSpec("tree-block-node", "tree", "占据整行", "对比普通节点和占据整行的节点。", block_node),
    DemoSpec(
        "tree-style-class",
        "tree",
        "自定义语义结构的样式和类",
        "通过对象或命名函数定制 Tree，并适配亮暗主题。",
        semantic_style,
        javascript=TREE_SEMANTIC_STYLES_JS,
    ),
    DemoSpec(
        "tree-dash-state",
        "tree",
        "Dash 状态回调",
        "区分选择、勾选、展开和右键事件及其累计次数。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def _register_controlled_callbacks(app):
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
        Input("tree-controlled", "expandedKeys"),
        Input("tree-controlled", "selectedKeys"),
        Input("tree-controlled", "checkedKeys"),
    )
    def show_controlled_tree(expanded, selected, checked):
        return f"expandedKeys={expanded!r}\nselectedKeys={selected!r}\ncheckedKeys={checked!r}"


def _register_drag_callback(app):
    @app.callback(
        Output("tree-draggable", "treeData"),
        Output("tree-draggable-output", "children"),
        Input("tree-draggable", "n_drops"),
        State("tree-draggable", "dropInfo"),
        State("tree-draggable", "eventKey"),
        State("tree-draggable", "treeData"),
        prevent_initial_call=True,
    )
    def reorder_tree(n_drops, drop_info, target_key, tree_data):
        from dash import no_update

        if not drop_info or target_key is None:
            return no_update, no_update
        updated = _move_tree_node(tree_data, drop_info, target_key)
        drag_key = (drop_info.get("dragNode") or {}).get("key")
        return updated, f"已将 {drag_key} 放置到 {target_key}，累计 {n_drops} 次"


def _register_async_callback(app):
    @app.callback(
        Output("tree-async", "treeData"),
        Output("tree-async-output", "children"),
        Input("tree-async", "loadedNode"),
        State("tree-async", "n_loads"),
        State("tree-async", "treeData"),
        prevent_initial_call=True,
    )
    def append_async_nodes(node, n_loads, tree_data):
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
        return updated, f"已加载节点 {loaded_key}，累计加载 {n_loads} 次"


def _register_search_callback(app):
    @app.callback(
        Output("tree-search", "filterTreeNode"),
        Output("tree-search", "expandedKeys"),
        Input("tree-search-input", "value"),
    )
    def search_tree(value):
        query = (value or "").lower()
        expanded = ["0-0", "0-0-0"] if query else []
        return {"function": "tree.filterNode", "options": {"query": query}}, expanded


def _register_line_callback(app):
    @app.callback(
        Output("tree-line", "showLine"),
        Output("tree-line", "showIcon"),
        Input("tree-line-enabled", "checked"),
        Input("tree-line-leaf", "checked"),
        Input("tree-line-icon", "checked"),
    )
    def update_tree_line(show_line, show_leaf, show_icon):
        return ({"showLeafIcon": show_leaf} if show_line else False), show_icon


def _register_state_callback(app):
    @app.callback(
        Output("tree-state-output", "code"),
        Input("tree-state", "eventType"),
        Input("tree-state", "eventKey"),
        Input("tree-state", "selectedKeys"),
        Input("tree-state", "checkedKeys"),
        Input("tree-state", "expandedKeys"),
        Input("tree-state", "n_selects"),
        Input("tree-state", "n_checks"),
        Input("tree-state", "n_expands"),
        Input("tree-state", "n_right_clicks"),
    )
    def show_tree_state(
        event_type,
        event_key,
        selected,
        checked,
        expanded,
        n_selects,
        n_checks,
        n_expands,
        n_right_clicks,
    ):
        return (
            f"eventType={event_type!r}\neventKey={event_key!r}\nselectedKeys={selected!r}\n"
            f"checkedKeys={checked!r}\nexpandedKeys={expanded!r}\nn_selects={n_selects}\n"
            f"n_checks={n_checks}\nn_expands={n_expands}\nn_right_clicks={n_right_clicks}"
        )


def register_callbacks(app):
    _register_controlled_callbacks(app)
    _register_drag_callback(app)
    _register_async_callback(app)
    _register_search_callback(app)
    _register_line_callback(app)
    _register_state_callback(app)
