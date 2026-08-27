from __future__ import annotations

from typing import Any

from dash import Input, Output

import dash_antd_components as dac

from ..spec import DemoSpec


def _data_source(length: int = 20):
    return [
        {
            "key": str(index),
            "title": f"content{index + 1}",
            "description": f"description of content{index + 1}",
            "disabled": index % 4 == 0,
        }
        for index in range(length)
    ]


def _initial_target_keys(data_source):
    return [item["key"] for item in data_source if int(item["key"]) > 10]


def basic():
    data_source = _data_source()
    return dac.Transfer(
        dataSource=data_source,
        titles=["源列表", "目标列表"],
        targetKeys=_initial_target_keys(data_source),
        selectedKeys=[],
    )


def one_way():
    data_source = _data_source()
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
            ),
        ],
        vertical=True,
        gap="medium",
        className="w-full",
    )


def search():
    data_source = _data_source()
    return dac.Transfer(
        dataSource=data_source,
        showSearch=True,
        filterOption={"function": "transfer.filterDescription"},
        targetKeys=[item["key"] for item in data_source if int(item["key"]) % 2 == 0],
        styles={"section": {"width": 280}},
    )


def advanced():
    data_source = _data_source()
    return dac.Transfer(
        dataSource=data_source,
        showSearch=True,
        styles={"section": {"width": 250, "height": 300}},
        actions=["向右", "向左"],
        targetKeys=[item["key"] for item in data_source if int(item["key"]) % 2 == 0],
        render={"function": "transfer.renderDescription"},
        footer={"function": "transfer.renderFooter"},
    )


def custom_item():
    data_source = _data_source()
    return dac.Transfer(
        dataSource=data_source,
        styles={"section": {"width": 300, "height": 300}},
        targetKeys=[item["key"] for item in data_source if int(item["key"]) % 2 == 0],
        render={"function": "transfer.renderItem"},
    )


def custom_actions():
    data_source = _data_source()
    return dac.Transfer(
        dataSource=data_source,
        targetKeys=_initial_target_keys(data_source),
        selectedKeys=[],
        actions=["移动到右侧", "移动到左侧"],
    )


def pagination():
    data_source = _data_source(40)
    return dac.Transfer(
        dataSource=data_source,
        targetKeys=[item["key"] for item in data_source if int(item["key"]) % 3 == 0],
        pagination={"pageSize": 5, "simple": True},
        oneWay=True,
        showSearch=True,
    )


def select_all_labels():
    data_source = _data_source(10)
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
    data_source = _data_source()
    shared: dict[str, Any] = {
        "dataSource": data_source,
        "targetKeys": _initial_target_keys(data_source),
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
                styles={"function": "transfer.warningStyles"},
            ),
        ],
        vertical=True,
        gap="large",
        className="w-full",
    )


def dash_state():
    data_source = _data_source()
    initial_target_keys = _initial_target_keys(data_source)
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
                styles={"section": {"width": 260}},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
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
                                "scrollPosition=None\n"
                                "value=0\n"
                                "selectedRowKeys=0\n"
                                "searchValue=0\n"
                                "scrollDirection=0"
                            ),
                            id="transfer-state-output",
                            className="m-0 max-h-72 overflow-auto rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                            theme="system",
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

dacfuncs.transfer.renderDescription = function (item) {
    return String(item.title) + "-" + String(item.description);
};

dacfuncs.transfer.renderFooter = function (_, info) {
    var direction = info && info.direction === "left" ? "源列表" : "目标列表";
    return React.createElement(
        "div",
        { style: { padding: "8px 12px", color: "var(--ant-color-text-secondary)" } },
        direction + "底部"
    );
};

dacfuncs.transfer.renderItem = function (item) {
    return React.createElement(
        "span",
        {
            className: "text-[var(--ant-color-text)]",
        },
        String(item.title) + " - " + String(item.description)
    );
};

dacfuncs.transfer.targetSelectAllLabel = function (info) {
    return String(info.selectedCount) + "/" + String(info.totalCount);
};

dacfuncs.transfer.warningStyles = function (info) {
    if (info && info.props && info.props.status === "warning") {
        return {
            section: {
                backgroundColor: "var(--ant-color-warning-bg)",
                borderColor: "var(--ant-color-warning-border)"
            },
            header: {
                color: "var(--ant-color-warning-text)",
                fontWeight: "normal"
            }
        };
    }
    return {};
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
    Input("transfer-state", "value"),
    Input("transfer-state", "selectedRowKeys"),
    Input("transfer-state", "searchValue"),
    Input("transfer-state", "scrollDirection"),
)
def show_transfer_state(*values):
    names = [
        "targetKeys", "selectedKeys", "sourceSelectedKeys", "targetSelectedKeys",
        "direction", "moveKeys", "searchDirection", "searchValue",
        "scrollDirection", "scrollPosition", "value",
        "selectedRowKeys", "searchValue", "scrollDirection",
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
        "为较大数据集启用分页，并与搜索和单向模式组合",
        pagination,
        wide=True,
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
        "通过 styles、classNames 对象及命名函数定制语义结构",
        semantic_style,
        wide=True,
        javascript=TRANSFER_JS,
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


def register_callbacks(app):
    @app.callback(Output("transfer-one-way", "disabled"), Input("transfer-disabled-switch", "checked"))
    def toggle_transfer_disabled(checked):
        return bool(checked)

    @app.callback(
        Output("transfer-state-output", "code"),
        inputs={
            "target_keys": Input("transfer-state", "targetKeys"),
            "selected_keys": Input("transfer-state", "selectedKeys"),
            "source_selected_keys": Input("transfer-state", "sourceSelectedKeys"),
            "target_selected_keys": Input("transfer-state", "targetSelectedKeys"),
            "direction": Input("transfer-state", "direction"),
            "move_keys": Input("transfer-state", "moveKeys"),
            "search_direction": Input("transfer-state", "searchDirection"),
            "search_value": Input("transfer-state", "searchValue"),
            "scroll_direction": Input("transfer-state", "scrollDirection"),
            "scroll_position": Input("transfer-state", "scrollPosition"),
            "value": Input("transfer-state", "targetKeys"),
            "selectedRowKeys": Input("transfer-state", "targetSelectedKeys"),
            "searchValue": Input("transfer-state", "searchValue"),
            "scrollDirection": Input("transfer-state", "scrollDirection"),
        },
    )
    def show_transfer_state(**values):
        return "\n".join(f"{name}={value!r}" for name, value in values.items())
