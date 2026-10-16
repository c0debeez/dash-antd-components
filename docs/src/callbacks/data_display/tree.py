"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

import dash_antd_components as dac

from ...utils.i18n import localize_component, normalize_locale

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
            "locale": State("locale", "data"),
        },
    )
    def reorder_tree(drop_info, target_key, tree_data, locale):
        from dash import no_update

        if not drop_info or target_key is None:
            return no_update, no_update
        updated = move_tree_node(tree_data, drop_info, target_key)
        drag_key = (drop_info.get("dragNode") or {}).get("key")
        message = (
            f"Moved {drag_key} to {target_key}" if normalize_locale(locale) == "en-us" else f"已将 {drag_key} 放置到 {target_key}"
        )
        return updated, message


def register_async_callback(app):
    @app.callback(
        Output("tree-async", "treeData"),
        Output("tree-async-output", "children"),
        prevent_initial_call=True,
        inputs={
            "node": Input("tree-async", "loadedNode"),
            "tree_data": State("tree-async", "treeData"),
            "locale": State("locale", "data"),
        },
    )
    def append_async_nodes(node, tree_data, locale):
        from dash import no_update

        if not node or node.get("isLeaf"):
            return no_update, no_update
        loaded_key = str(node.get("key"))
        updated = [dict(node) for node in tree_data]
        for node in updated:
            if str(node.get("key")) == loaded_key and not node.get("children"):
                node["children"] = [
                    {"title": localize_component("子节点", locale), "key": f"{loaded_key}-0", "isLeaf": True},
                    {"title": localize_component("子节点", locale), "key": f"{loaded_key}-1", "isLeaf": True},
                ]
        message = f"Loaded node {loaded_key}" if normalize_locale(locale) == "en-us" else f"已加载节点 {loaded_key}"
        return updated, message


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


def register_line_callback(app):
    @app.callback(
        Output("tree-line", "showLine"),
        Output("tree-line", "showIcon"),
        inputs={
            "show_line": Input("tree-line-enabled", "checked"),
            "show_leaf": Input("tree-line-leaf", "checked"),
            "show_icon": Input("tree-line-icon", "checked"),
        },
    )
    def update_tree_line(show_line, show_leaf, show_icon):
        return ({"showLeafIcon": show_leaf} if show_line else False), show_icon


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


def register_callbacks(app):
    register_controlled_callbacks(app)
    register_drag_callback(app)
    register_async_callback(app)
    register_search_callback(app)
    register_line_callback(app)
    register_state_callback(app)
