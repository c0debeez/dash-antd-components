from __future__ import annotations

from typing import Any

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec


def build_data_source(length: int = 20):
    return [
        {
            "key": str(index),
            "title": f"content{index + 1}",
            "description": f"description of content{index + 1}",
            "disabled": index % 4 == 0,
        }
        for index in range(length)
    ]


def get_initial_target_keys(data_source):
    return [item["key"] for item in data_source if int(item["key"]) > 10]


def basic():
    data_source = build_data_source()
    return dac.Transfer(
        dataSource=data_source,
        titles=["源列表", "目标列表"],
        targetKeys=get_initial_target_keys(data_source),
        selectedKeys=[],
    )


def one_way():
    data_source = build_data_source()
    return dac.Flex(
        [
            dac.Transfer(
                id="transfer-one-way",
                dataSource=data_source,
                titles=["源列表", "目标列表"],
                targetKeys=[item["key"] for item in data_source if int(item["key"]) % 3 > 1],
                selectedKeys=[],
                oneWay=True,
                disabled=False,
            ),
            dac.Switch(
                id="transfer-disabled-switch",
                checked=False,
                checkedChildren="禁用",
                unCheckedChildren="禁用",
                style={"alignSelf": "flex-start"},
            ),
        ],
        vertical=True,
        gap="medium",
        className="w-full",
    )


def search():
    data_source = build_data_source()
    return dac.Transfer(
        dataSource=data_source,
        showSearch=True,
        filterOption={"function": "transfer.filterDescription"},
        targetKeys=[item["key"] for item in data_source if int(item["key"]) % 2 == 0],
        styles={"section": {"flex": "1 1 0", "minWidth": 0, "maxWidth": 280}},
    )


def advanced():
    data_source = [{**item, "title": f"{item['title']}-{item['description']}"} for item in build_data_source()]
    return dac.Transfer(
        dataSource=data_source,
        showSearch=True,
        styles={"section": {"flex": "1 1 0", "minWidth": 0, "maxWidth": 250, "height": 300}},
        actions=["向右", "向左"],
        targetKeys=[item["key"] for item in data_source if int(item["key"]) % 2 == 0],
        footer={"function": "transfer.renderFooter"},
    )


def custom_item():
    data_source = [
        {
            **item,
            "title": html.Span(
                f"{item['title']} - {item['description']}",
                className="text-[var(--ant-color-text)]",
            ),
        }
        for item in build_data_source()
    ]
    return dac.Transfer(
        dataSource=data_source,
        styles={"section": {"flex": "1 1 0", "minWidth": 0, "maxWidth": 300, "height": 300}},
        targetKeys=[item["key"] for item in data_source if int(item["key"]) % 2 == 0],
    )


def custom_actions():
    data_source = build_data_source()
    return dac.Transfer(
        dataSource=data_source,
        targetKeys=get_initial_target_keys(data_source),
        selectedKeys=[],
        actions=["移动到右侧", "移动到左侧"],
    )


def pagination():
    data_source = build_data_source(2000)
    return dac.Transfer(
        dataSource=data_source,
        targetKeys=[item["key"] for item in data_source if int(item["key"]) % 3 == 0],
        pagination=True,
    )


def table_transfer():
    return dac.Transfer(
        id="transfer-table",
        dataSource=build_data_source(12),
        targetKeys=["1", "2", "3"],
        selectedKeys=[],
        showSearch=True,
        filterOption={"function": "dataEntryTransfer.filter"},
        listRender={
            "function": "dataEntryTransfer.table",
            "options": {"title": "名称", "description": "说明"},
        },
        styles={"section": {"flex": "1 1 0", "minWidth": 0}},
    )


def tree_transfer():
    tree = [
        {"key": "0", "title": "节点 0"},
        {
            "key": "1",
            "title": "节点 1",
            "children": [
                {"key": "1-0", "title": "节点 1-0"},
                {"key": "1-1", "title": "节点 1-1"},
            ],
        },
        {"key": "2", "title": "节点 2"},
    ]
    records = [{"key": node["key"], "title": node["title"]} for node in tree]
    records.extend(child for node in tree for child in node.get("children", []))
    return dac.Transfer(
        id="transfer-tree",
        dataSource=records,
        targetKeys=["1-0"],
        selectedKeys=[],
        showSelectAll=False,
        listRender={"function": "dataEntryTransfer.tree", "options": {"nodes": tree}},
        styles={"section": {"flex": "1 1 0", "minWidth": 0}},
    )


def select_all_labels():
    data_source = build_data_source(10)
    return dac.Transfer(
        dataSource=data_source,
        targetKeys=[item["key"] for item in data_source if int(item["key"]) % 3 > 1],
        selectAllLabels=[
            "全选",
            {"function": "transfer.targetSelectAllLabel"},
        ],
    )


def status():
    return dac.Flex(
        [
            dac.Transfer(dataSource=[], targetKeys=[], status="error"),
            dac.Transfer(dataSource=[], targetKeys=[], status="warning", showSearch=True),
        ],
        vertical=True,
        gap="medium",
        className="w-full",
    )


def semantic_style():
    data_source = build_data_source()
    shared: dict[str, Any] = {
        "dataSource": data_source,
        "targetKeys": get_initial_target_keys(data_source),
        "classNames": {
            "section": "bg-[var(--ant-color-fill-quaternary)]",
            "header": "text-[var(--ant-color-primary)]",
        },
    }
    return dac.Flex(
        [
            dac.Transfer(
                **shared,
                status="error",
                styles={"header": {"fontWeight": "bold"}},
            ),
            dac.Transfer(
                **shared,
                status="warning",
                styles={
                    "section": {
                        "backgroundColor": "var(--ant-color-warning-bg)",
                        "borderColor": "var(--ant-color-warning-border)",
                    },
                    "header": {"color": "var(--ant-color-warning-text)", "fontWeight": "normal"},
                },
            ),
        ],
        vertical=True,
        gap="large",
        className="w-full",
    )


def dash_state():
    data_source = build_data_source()
    initial_target_keys = get_initial_target_keys(data_source)
    return dac.Flex(
        [
            dac.Transfer(
                id="transfer-state",
                dataSource=data_source,
                persistence=True,
                persisted_props=["targetKeys"],
                persistence_type="local",
                titles=["源列表", "目标列表"],
                targetKeys=initial_target_keys,
                selectedKeys=[],
                sourceSelectedKeys=[],
                targetSelectedKeys=[],
                showSearch=True,
                styles={"section": {"flex": "1 1 0", "minWidth": 0, "maxWidth": 260}},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            (
                                f"targetKeys={initial_target_keys!r}\n"
                                "selectedKeys=[]\n"
                                "sourceSelectedKeys=[]\n"
                                "targetSelectedKeys=[]\n"
                                "direction=None\n"
                                "moveKeys=[]\n"
                                "searchDirection=None\n"
                                "searchValue=None\n"
                                "scrollDirection=None\n"
                                "scrollPosition=None"
                            ),
                            id="transfer-state-output",
                            className="m-0 max-h-72 overflow-auto rounded bg-[var(--ant-color-fill-quaternary)] p-3",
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
        className="w-full",
    )


TRANSFER_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.transfer = dacfuncs.transfer || {};

dacfuncs.transfer.filterDescription = function (inputValue, option) {
    return String(option && option.description || "")
        .toLowerCase()
        .includes(String(inputValue || "").toLowerCase());
};



dacfuncs.transfer.renderFooter = function (_, info) {
    var direction = info && info.direction === "left" ? "源列表" : "目标列表";
    return React.createElement(
        "div",
        { style: { padding: "8px 12px", color: "var(--ant-color-text-secondary)" } },
        direction + "底部"
    );
};



dacfuncs.transfer.targetSelectAllLabel = function (info) {
    return String(info.selectedCount) + "/" + String(info.totalCount);
};


"""

TRANSFER_LIST_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntryTransfer = dacfuncs.dataEntryTransfer || {};

dacfuncs.dataEntryTransfer.filter = function (query, item) {
    return [item.title, item.description].some(text => text.toLowerCase().includes(query.toLowerCase()));
};

dacfuncs.dataEntryTransfer.table = function (list, labels) {
    const columns = [{dataIndex: "title", title: labels.title}];
    if (list.direction === "left") columns.push({dataIndex: "description", title: labels.description});
    const visible = new Set(list.filteredItems.map(item => item.key));
    return React.createElement(window.dash_antd_components.Table, {
        rowKey: "key", size: "small", pagination: false,
        columns, dataSource: list.filteredItems, selectedRowKeys: list.selectedKeys,
        scroll: {x: "max-content", y: 230},
        rowSelection: {getCheckboxProps: item => ({disabled: list.disabled || item.disabled})},
        setProps: ({selectedRowKeys}) => {
            if (!selectedRowKeys) return;
            const hidden = list.selectedKeys.filter(key => !visible.has(key));
            list.onItemSelectAll([...new Set([...hidden, ...selectedRowKeys])], "replace");
        },
    });
};

dacfuncs.dataEntryTransfer.tree = function (list, options, context) {
    if (list.direction !== "left") return undefined;
    const moved = new Set(context.props.targetKeys);
    function mark(nodes) {
        return nodes.map(node => ({...node, disabled: moved.has(node.key) || list.disabled,
            children: node.children ? mark(node.children) : undefined}));
    }
    return React.createElement(window.dash_antd_components.Tree, {
        treeData: mark(options.nodes),
        checkable: true, checkStrictly: true, defaultExpandAll: true, selectable: false,
        checkedKeys: [...moved, ...list.selectedKeys],
        setProps: ({checkedKeys, eventKey, eventType}) => {
            if (eventType === "check" && !moved.has(eventKey)) {
                list.onItemSelect(eventKey, checkedKeys.checked.includes(eventKey));
            }
        },
    });
};
"""

ONE_WAY_CALLBACK = """
@app.callback(
    Output("transfer-one-way", "disabled"),
    Input("transfer-disabled-switch", "checked"),
)
def toggle_transfer_disabled(checked):
    return bool(checked)
"""

STATE_CALLBACK = """
@app.callback(
    Output("transfer-state-output", "code"),
    Input("transfer-state", "targetKeys"),
    Input("transfer-state", "selectedKeys"),
    Input("transfer-state", "sourceSelectedKeys"),
    Input("transfer-state", "targetSelectedKeys"),
    Input("transfer-state", "direction"),
    Input("transfer-state", "moveKeys"),
    Input("transfer-state", "searchDirection"),
    Input("transfer-state", "searchValue"),
    Input("transfer-state", "scrollDirection"),
    Input("transfer-state", "scrollPosition"),
)
def show_transfer_state(*values):
    names = [
        "targetKeys", "selectedKeys", "sourceSelectedKeys", "targetSelectedKeys",
        "direction", "moveKeys", "searchDirection", "searchValue",
        "scrollDirection", "scrollPosition",
    ]
    return "\\n".join(f"{name}={value!r}" for name, value in zip(names, values))
"""

DEMOS = (
    DemoSpec(
        "transfer-basic",
        "transfer",
        "基本用法",
        "受控管理目标项和两侧选中项，并监听移动、选择与滚动事件",
        basic,
        wide=True,
    ),
    DemoSpec(
        "transfer-one-way",
        "transfer",
        "单向样式",
        "通过 oneWay 展示单向穿梭框，并同步控制禁用状态",
        one_way,
        wide=True,
        python_callback=ONE_WAY_CALLBACK,
    ),
    DemoSpec(
        "transfer-search",
        "transfer",
        "带搜索框",
        "显示两侧搜索框，并通过命名浏览器函数按描述筛选",
        search,
        wide=True,
        javascript=TRANSFER_JS,
    ),
    DemoSpec(
        "transfer-advanced",
        "transfer",
        "高级用法",
        "自定义操作文案、列表尺寸、行渲染与两侧底部内容",
        advanced,
        wide=True,
        javascript=TRANSFER_JS,
    ),
    DemoSpec(
        "transfer-custom-item",
        "transfer",
        "自定义渲染行数据",
        "render 函数可以分别返回显示节点和用于搜索、提示的文本值",
        custom_item,
        wide=True,
        javascript=TRANSFER_JS,
    ),
    DemoSpec(
        "transfer-actions",
        "transfer",
        "自定义操作按钮",
        "actions 使用字符串数组自定义两个方向的操作按钮",
        custom_actions,
        wide=True,
    ),
    DemoSpec(
        "transfer-pagination",
        "transfer",
        "分页",
        "对 2,000 条数据进行双向穿梭和分页。",
        pagination,
        wide=True,
    ),
    DemoSpec(
        "transfer-table",
        "transfer",
        "表格穿梭框",
        "在两个表格中搜索、选择并移动数据行。",
        table_transfer,
        javascript=TRANSFER_LIST_JS,
        wide=True,
    ),
    DemoSpec(
        "transfer-tree",
        "transfer",
        "树穿梭框",
        "勾选树节点进行移动，已移动的节点会在源树中禁用。",
        tree_transfer,
        javascript=TRANSFER_LIST_JS,
    ),
    DemoSpec(
        "transfer-select-all-labels",
        "transfer",
        "自定义全选文案",
        "分别使用固定文案和命名函数显示两侧的全选状态",
        select_all_labels,
        wide=True,
        javascript=TRANSFER_JS,
    ),
    DemoSpec(
        "transfer-status",
        "transfer",
        "自定义状态",
        "使用 status 展示 error 和 warning 校验状态",
        status,
        wide=True,
    ),
    DemoSpec(
        "transfer-style-class",
        "transfer",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
        wide=True,
    ),
    DemoSpec(
        "transfer-dash-state",
        "transfer",
        "Dash 状态回调",
        "区分移动、选择、搜索和滚动事件及其 JSON 安全状态",
        dash_state,
        wide=True,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
