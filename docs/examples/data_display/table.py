from __future__ import annotations

from typing import Any, TypedDict

from dash import Input, Output, State, ctx, html
from dash.exceptions import PreventUpdate

import dash_antd_components as dac

from ..spec import DemoSpec


class TableRow(TypedDict):
    key: str
    name: str
    age: int
    address: str
    tags: list[str]


DATA: list[TableRow] = [
    {
        "key": str(index),
        "name": name,
        "age": age,
        "address": address,
        "tags": tags,
    }
    for index, (name, age, address, tags) in enumerate(
        [
            ("胡彦斌", 32, "北京市朝阳区湖底公园 1 号", ["nice", "developer"]),
            ("胡彦祖", 42, "上海市静安区湖底公园 1 号", ["loser"]),
            ("胡彦博", 28, "杭州市西湖区湖底公园 1 号", ["cool", "teacher"]),
            ("胡彦杰", 36, "南京市鼓楼区湖底公园 1 号", ["engineer"]),
            ("胡彦凯", 24, "深圳市南山区湖底公园 1 号", ["designer"]),
            ("胡彦安", 31, "成都市武侯区湖底公园 1 号", ["manager"]),
        ],
        start=1,
    )
]

BASIC_COLUMNS = [
    {"title": "姓名", "dataIndex": "name", "key": "name"},
    {"title": "年龄", "dataIndex": "age", "key": "age"},
    {"title": "住址", "dataIndex": "address", "key": "address"},
]

FULL_COLUMNS: list[dict[str, Any]] = [
    {"title": "姓名", "dataIndex": "name", "key": "name", "width": 140},
    {
        "title": "年龄",
        "dataIndex": "age",
        "key": "age",
        "width": 100,
        "sorter": {"function": "table.compareAge"},
    },
    {
        "title": "住址",
        "dataIndex": "address",
        "key": "address",
        "filters": [
            {"text": "北京", "value": "北京"},
            {"text": "上海", "value": "上海"},
            {"text": "杭州", "value": "杭州"},
        ],
        "onFilter": {"function": "table.filterAddress"},
    },
]

REMOTE_COLUMNS = [
    {"title": "姓名", "dataIndex": "name", "key": "name"},
    {"title": "年龄", "dataIndex": "age", "key": "age", "sorter": True},
    {
        "title": "住址",
        "dataIndex": "address",
        "key": "address",
        "filters": [{"text": city, "value": city} for city in ("北京", "上海", "杭州")],
    },
]

TABLE_JS_HEADER = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
var dac = window.dash_antd_components;
dacfuncs.table = dacfuncs.table || {};
"""

TABLE_COMPARE_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.compareAge = function (left, right) {
    return Number(left.age || 0) - Number(right.age || 0);
};

dacfuncs.table.filterAddress = function (value, record) {
    return String(record.address || "").indexOf(String(value)) === 0;
};

"""
)

TABLE_EXPAND_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.expandedRow = function (record) {
    return React.createElement(
        "p",
        { style: { margin: 0 } },
        "姓名：", record.name, "；住址：", record.address
    );
};

dacfuncs.table.rowExpandable = function (record) {
    return Number(record.age || 0) !== 42;
};
"""
)

TABLE_BORDERED_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.footer = function (currentPageData) {
    return "当前页共 " + currentPageData.length + " 条数据";
};

"""
)

TABLE_STYLES_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.semanticStyles = function (info) {
    var bordered = Boolean(info && info.props && info.props.bordered);
    return {
        root: {
            border: "1px solid var(--ant-color-border-secondary)",
            borderRadius: "var(--ant-border-radius-lg)",
            overflow: "hidden"
        },
        header: {
            cell: {
                background: bordered
                    ? "var(--ant-color-primary-bg)"
                    : "var(--ant-color-fill-alter)"
            }
        },
        body: {
            wrapper: { background: "var(--ant-color-bg-container)" }
        }
    };
};
"""
)

TABLE_ACTION_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.renderAction = function () {
    return React.createElement("a", { href: "#table-fixed-columns" }, "操作");
};
"""
)

TABLE_RENDER_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.renderName = function (text) {
    return React.createElement("a", { href: "#table-basic" }, text);
};

dacfuncs.table.renderTags = function (tags) {
    return React.createElement(
        dac.Flex,
        { gap: "small", align: "center", wrap: true },
        (tags || []).map(function (tag) {
            return React.createElement(
                "span",
                { key: String(tag) },
                React.createElement(
                    dac.Tag,
                    { color: tag === "loser" ? "volcano" : (tag.length > 5 ? "geekblue" : "green") },
                    String(tag).toUpperCase()
                )
            );
        })
    );
};

dacfuncs.table.renderActions = function (_, record) {
    return React.createElement(
        dac.Space,
        { size: "medium" },
        React.createElement("a", null, "邀请 " + record.name),
        React.createElement("a", null, "删除")
    );
};
"""
)

TABLE_ADVANCED_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.compareName = function (left, right) {
    return String(left.name || "").localeCompare(String(right.name || ""));
};

dacfuncs.table.compareAddress = function (left, right) {
    return String(left.address || "").localeCompare(String(right.address || ""));
};

dacfuncs.table.filterSearch = function (input, item) {
    return String(item.text || "").toLowerCase().indexOf(String(input || "").toLowerCase()) >= 0;
};

dacfuncs.table.mergeNameCell = function (_, index) {
    return index === 0 ? { rowSpan: 2 } : (index === 1 ? { rowSpan: 0 } : {});
};

dacfuncs.table.mergeAddressCell = function (_, index) {
    return index === 3 ? { colSpan: 0 } : {};
};

dacfuncs.table.nestedTable = function (record) {
    return React.createElement(
        dac.Table,
        {
            size: "small",
            pagination: false,
            columns: [
                { title: "日期", dataIndex: "date", key: "date" },
                { title: "名称", dataIndex: "name", key: "name" },
                { title: "状态", dataIndex: "status", key: "status" }
            ],
            dataSource: [
                { key: record.key + "-1", date: "2026-08-01", name: record.name, status: "已完成" },
                { key: record.key + "-2", date: "2026-08-02", name: record.name, status: "处理中" }
            ]
        }
    );
};

dacfuncs.table.renderTooltip = function (value) {
    return React.createElement(dac.Tooltip, { title: value }, value);
};

dacfuncs.table.renderDragHandle = function () {
    return React.createElement(dac.Icon, {
        icon: "holder",
        style: { color: "var(--ant-color-text-tertiary)" }
    });
};
"""
)

TABLE_FILTER_NAME_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.filterName = function (value, record) {
    return String(record.name || "").indexOf(String(value)) === 0;
};
"""
)

TABLE_FILTER_SEARCH_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.filterName = function (value, record) {
    return String(record.name || "").indexOf(String(value)) === 0;
};
dacfuncs.table.filterSearch = function (input, item) {
    return String(item.text || "").toLowerCase().indexOf(String(input || "").toLowerCase()) >= 0;
};
"""
)

TABLE_MULTI_SORT_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.compareName = function (left, right) {
    return String(left.name || "").localeCompare(String(right.name || ""));
};
dacfuncs.table.compareAge = function (left, right) {
    return Number(left.age || 0) - Number(right.age || 0);
};
dacfuncs.table.compareAddress = function (left, right) {
    return String(left.address || "").localeCompare(String(right.address || ""));
};
"""
)

TABLE_MERGE_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.mergeNameCell = function (_, index) {
    return index === 0 ? { rowSpan: 2 } : (index === 1 ? { rowSpan: 0 } : {});
};
dacfuncs.table.mergeAddressCell = function (_, index) {
    return index === 3 ? { colSpan: 0 } : {};
};
"""
)

TABLE_NESTED_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.nestedTable = function (record) {
    return React.createElement(
        dac.Table,
        {
            size: "small",
            pagination: false,
            columns: [
                { title: "日期", dataIndex: "date", key: "date" },
                { title: "名称", dataIndex: "name", key: "name" },
                { title: "状态", dataIndex: "status", key: "status" }
            ],
            dataSource: [
                { key: record.key + "-1", date: "2026-08-01", name: record.name, status: "已完成" },
                { key: record.key + "-2", date: "2026-08-02", name: record.name, status: "处理中" }
            ]
        }
    );
};
"""
)

TABLE_TOOLTIP_JS = (
    TABLE_JS_HEADER
    + """
dacfuncs.table.renderTooltip = function (value) {
    return React.createElement(dac.Tooltip, { title: value }, value);
};
"""
)


def basic():
    return dac.Table(
        columns=[
            {"title": "姓名", "dataIndex": "name", "key": "name", "render": {"function": "table.renderName"}},
            {"title": "年龄", "dataIndex": "age", "key": "age"},
            {"title": "住址", "dataIndex": "address", "key": "address"},
            {"title": "标签", "dataIndex": "tags", "key": "tags", "render": {"function": "table.renderTags"}},
            {"title": "操作", "key": "action", "render": {"function": "table.renderActions"}},
        ],
        dataSource=DATA[:3],
        pagination=False,
    )


def column_components():
    return dac.Table(
        [
            dac.TableColumn(title="姓名", dataIndex="name", key="name", width=140),
            dac.TableColumn(
                title="年龄",
                dataIndex="age",
                key="age",
                sorter={"function": "table.compareAge"},
                defaultSortOrder="ascend",
                sortDirections=["ascend", "descend"],
            ),
            dac.TableColumn(
                title="住址",
                dataIndex="address",
                key="address",
                ellipsis={"showTitle": True},
                responsive=["md", "lg", "xl", "xxl"],
            ),
        ],
        dataSource=DATA[:4],
        pagination=False,
    )


def row_selection():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="table-selection-type",
                options=[{"label": "复选", "value": "checkbox"}, {"label": "单选", "value": "radio"}],
                value="checkbox",
                optionType="button",
                style={"width": "fit-content"},
            ),
            dac.Table(
                id="table-selection",
                columns=BASIC_COLUMNS,
                dataSource=DATA[:4],
                rowSelection={"type": "checkbox"},
                selectedRowKeys=[],
                pagination=False,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "selectedRowKeys=[]\nselectedRows=[]",
                            id="table-selection-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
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
    )


def selection_actions():
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Button("重新加载并清空", id="table-selection-reload", type="primary"),
                    dac.Text("已选择 0 项", id="table-selection-action-status"),
                ]
            ),
            dac.Table(
                id="table-selection-action",
                columns=BASIC_COLUMNS,
                dataSource=DATA,
                rowSelection={"type": "checkbox"},
                selectedRowKeys=[],
                pagination=False,
            ),
        ],
        vertical=True,
        gap="medium",
    )


def custom_selection():
    return dac.Table(
        id="table-custom-selection",
        columns=BASIC_COLUMNS,
        dataSource=DATA,
        rowSelection={
            "type": "checkbox",
            "selections": [
                {"key": "all", "text": "选择全部", "preset": "all"},
                {"key": "odd", "text": "选择奇数行", "preset": "odd"},
                {"key": "even", "text": "选择偶数行", "preset": "even"},
            ],
        },
        selectedRowKeys=[],
        pagination=False,
    )


def filter_sorter():
    return dac.Table(
        columns=FULL_COLUMNS,
        dataSource=DATA,
        pagination={"pageSize": 4},
    )


def tree_filter():
    columns = [
        {
            "title": "姓名",
            "dataIndex": "name",
            "key": "name",
            "filterMode": "tree",
            "filterSearch": True,
            "filters": [
                {"text": "胡姓用户", "value": "胡", "children": [{"text": "胡彦斌", "value": "胡彦斌"}]},
                {"text": "其他", "value": "其他"},
            ],
            "onFilter": {"function": "table.filterName"},
        },
        *BASIC_COLUMNS[1:],
    ]
    return dac.Table(columns=columns, dataSource=DATA, pagination=False)


def filter_search():
    columns = [
        {
            "title": "姓名",
            "dataIndex": "name",
            "key": "name",
            "filters": [{"text": row["name"], "value": row["name"]} for row in DATA],
            "filterSearch": {"function": "table.filterSearch"},
            "onFilter": {"function": "table.filterName"},
        },
        *BASIC_COLUMNS[1:],
    ]
    return dac.Table(columns=columns, dataSource=DATA, pagination=False)


def multiple_sorter():
    return dac.Table(
        columns=[
            {
                "title": "姓名",
                "dataIndex": "name",
                "key": "name",
                "sorter": {"compare": {"function": "table.compareName"}, "multiple": 1},
            },
            {
                "title": "年龄",
                "dataIndex": "age",
                "key": "age",
                "sorter": {"compare": {"function": "table.compareAge"}, "multiple": 2},
            },
            {
                "title": "住址",
                "dataIndex": "address",
                "key": "address",
                "sorter": {"compare": {"function": "table.compareAddress"}, "multiple": 3},
            },
        ],
        dataSource=DATA,
        pagination=False,
    )


def controlled_filter_sorter():
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Button("按年龄降序", id="table-controlled-sort"),
                    dac.Button("筛选北京", id="table-controlled-filter"),
                    dac.Button("清除筛选和排序", id="table-controlled-clear"),
                ],
                wrap=True,
            ),
            dac.Table(id="table-controlled", columns=FULL_COLUMNS, dataSource=DATA, pagination=False),
        ],
        vertical=True,
        gap="medium",
    )


def custom_filter_dropdown():
    return dac.Table(
        id="table-custom-filter",
        columns=[
            {"title": "姓名", "dataIndex": "name", "key": "name", "searchable": True},
            *BASIC_COLUMNS[1:],
        ],
        dataSource=DATA,
        pagination=False,
    )


def remote_data():
    return dac.Flex(
        [
            dac.Button("重新加载", id="table-remote-reload", icon=dac.Icon(icon="reload-outlined")),
            dac.Table(
                id="table-remote",
                columns=REMOTE_COLUMNS,
                dataSource=DATA[:3],
                rowSelection={"preserveSelectedRowKeys": True},
                selectedRowKeys=[],
                pagination={"pageSize": 3, "total": 30},
            ),
        ],
        vertical=True,
        gap="medium",
        align="flex-start",
    )


def sizes():
    return dac.Flex(
        [
            dac.Table(columns=BASIC_COLUMNS, dataSource=DATA[:3], size="medium", pagination=False),
            dac.Table(columns=BASIC_COLUMNS, dataSource=DATA[:3], size="small", pagination=False),
        ],
        vertical=True,
        gap="medium",
    )


def bordered():
    return dac.Table(
        bordered=True,
        title=html.Strong("用户信息"),
        footer={"function": "table.footer"},
        columns=BASIC_COLUMNS,
        dataSource=DATA[:3],
        pagination=False,
    )


def expandable():
    return dac.Table(
        id="table-expand",
        columns=BASIC_COLUMNS,
        dataSource=DATA[:4],
        expandable={
            "expandedRowRender": {"function": "table.expandedRow"},
            "forceRender": True,
            "rowExpandable": {
                "function": "table.rowExpandable",
            },
        },
        expandedRowKeys=[],
        pagination=False,
    )


def special_column_order():
    return dac.Table(
        columns=[
            {"type": "expand"},
            BASIC_COLUMNS[0],
            {"type": "selection"},
            *BASIC_COLUMNS[1:],
        ],
        dataSource=DATA[:4],
        rowSelection={"type": "checkbox"},
        selectedRowKeys=[],
        expandable={"expandedRowRender": {"function": "table.expandedRow"}},
        expandedRowKeys=[],
        pagination=False,
    )


def merged_cells():
    return dac.Table(
        bordered=True,
        columns=[
            {
                "title": "姓名",
                "dataIndex": "name",
                "key": "name",
                "onCell": {"function": "table.mergeNameCell"},
            },
            {"title": "年龄", "dataIndex": "age", "key": "age", "colSpan": 2},
            {
                "title": "住址",
                "dataIndex": "address",
                "key": "address",
                "colSpan": 0,
                "onCell": {"function": "table.mergeAddressCell"},
            },
        ],
        dataSource=DATA[:4],
        pagination=False,
    )


def tree_data():
    tree = [
        {
            "key": "1",
            "name": "一级节点",
            "age": 60,
            "address": "北京市",
            "children": [
                {
                    "key": "1-1",
                    "name": "二级节点",
                    "age": 42,
                    "address": "北京市朝阳区",
                },
                {
                    "key": "1-2",
                    "name": "二级节点",
                    "age": 36,
                    "address": "北京市海淀区",
                },
            ],
        },
        DATA[1],
    ]
    return dac.Flex(
        [
            dac.Space([dac.Text("父子节点选择联动"), dac.Switch(id="table-tree-check-strictly", checked=False)]),
            dac.Table(
                id="table-tree-data",
                columns=BASIC_COLUMNS,
                dataSource=tree,
                rowSelection={"type": "checkbox", "checkStrictly": False},
                selectedRowKeys=[],
                expandable={"defaultExpandAllRows": True, "indentSize": 24},
                pagination=False,
            ),
        ],
        vertical=True,
        gap="medium",
    )


def fixed_header():
    rows = [{**DATA[index % len(DATA)], "key": str(index + 1)} for index in range(20)]
    return dac.Table(
        columns=BASIC_COLUMNS,
        dataSource=rows,
        scroll={"y": 240},
        pagination=False,
    )


def auto_height():
    rows = [{**DATA[index % len(DATA)], "key": str(index + 1)} for index in range(30)]
    return html.Div(
        dac.Table(columns=BASIC_COLUMNS, dataSource=rows, scroll={"y": "calc(100vh - 420px)"}, pagination=False),
        style={"height": "min(420px, calc(100vh - 300px))", "minHeight": 260},
    )


def fixed_columns():
    columns = [
        {"title": "姓名", "dataIndex": "name", "key": "name", "fixed": "left", "width": 140},
        {"title": "年龄", "dataIndex": "age", "key": "age", "width": 100},
        *[
            {
                "title": f"地址 {index}",
                "dataIndex": "address",
                "key": f"address-{index}",
                "width": 180,
            }
            for index in range(1, 5)
        ],
        {
            "title": "操作",
            "key": "operation",
            "fixed": "right",
            "width": 100,
            "render": {"function": "table.renderAction"},
        },
    ]
    return dac.Table(
        columns=columns,
        dataSource=DATA[:4],
        scroll={"x": 1100},
        pagination=False,
    )


def stacked_fixed_columns():
    columns = [
        {"title": "姓名", "dataIndex": "name", "key": "name", "fixed": "start", "width": 140},
        {"title": "年龄", "dataIndex": "age", "key": "age", "width": 100},
        *[
            {
                "title": f"地址 {index}",
                "dataIndex": "address",
                "key": f"stack-{index}",
                "fixed": "start" if index == 1 else None,
                "width": 180,
            }
            for index in range(1, 13)
        ],
        {
            "title": "操作 1",
            "key": "action-1",
            "fixed": "end",
            "width": 100,
            "render": {"function": "table.renderAction"},
        },
        {"title": "操作 2", "key": "action-2", "width": 100, "render": {"function": "table.renderAction"}},
        {
            "title": "操作 3",
            "key": "action-3",
            "fixed": "end",
            "width": 100,
            "render": {"function": "table.renderAction"},
        },
    ]
    return dac.Table(bordered=True, columns=columns, dataSource=DATA, scroll={"x": "max-content"}, pagination=False)


def fixed_header_columns():
    rows = [{**DATA[index % len(DATA)], "key": str(index + 1)} for index in range(30)]
    columns = [
        {"title": "姓名", "dataIndex": "name", "key": "name", "fixed": "left", "width": 140},
        {"title": "年龄", "dataIndex": "age", "key": "age", "width": 100},
        *[
            {"title": f"住址 {index}", "dataIndex": "address", "key": f"fixed-both-{index}", "width": 180}
            for index in range(1, 5)
        ],
        {
            "title": "操作",
            "key": "action",
            "fixed": "right",
            "width": 100,
            "render": {"function": "table.renderAction"},
        },
    ]
    return dac.Table(columns=columns, dataSource=rows, scroll={"x": "max-content", "y": 275}, pagination=False)


def hidden_columns():
    return dac.Flex(
        [
            dac.CheckboxGroup(
                id="table-hidden-control",
                options=[{"label": item["title"], "value": item["key"]} for item in BASIC_COLUMNS],
                value=[item["key"] for item in BASIC_COLUMNS],
            ),
            dac.Table(id="table-hidden", columns=BASIC_COLUMNS, dataSource=DATA[:4], pagination=False),
        ],
        vertical=True,
        gap="medium",
    )


def grouping_columns():
    return dac.Table(
        columns=[
            {
                "title": "姓名",
                "dataIndex": "name",
                "key": "name",
                "width": 140,
                "rowScope": "row",
            },
            {
                "title": "其他信息",
                "children": [
                    {"title": "年龄", "dataIndex": "age", "key": "age"},
                    {
                        "title": "住址",
                        "children": [
                            {"title": "城市地址", "dataIndex": "address", "key": "address"},
                            {"title": "标签", "dataIndex": "tags", "key": "tags"},
                        ],
                    },
                ],
            },
        ],
        dataSource=DATA[:4],
        bordered=True,
        pagination=False,
    )


def editable_cells():
    return dac.Flex(
        [
            dac.Table(
                id="table-editable-cell",
                bordered=True,
                columns=[
                    {"title": "姓名", "dataIndex": "name", "key": "name", "editable": True},
                    *BASIC_COLUMNS[1:],
                ],
                dataSource=DATA[:4],
                pagination=False,
            ),
            dac.Text("编辑内容会直接写回 Table.dataSource。", type="secondary"),
        ],
        vertical=True,
        gap="small",
    )


def editable_rows():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="table-edit-row-key",
                options=[{"label": row["name"], "value": row["key"]} for row in DATA[:4]],
                value=DATA[0]["key"],
                optionType="button",
                style={"width": "fit-content"},
            ),
            dac.Space([dac.Text("姓名"), dac.Input(id="table-edit-row-name", value=DATA[0]["name"], style={"width": 240})]),
            dac.Button("保存当前行", id="table-edit-row-save", type="primary"),
            dac.Table(id="table-editable-row", bordered=True, columns=BASIC_COLUMNS, dataSource=DATA[:4], pagination=False),
        ],
        vertical=True,
        gap="small",
        align="flex-start",
    )


def nested_table():
    return dac.Table(
        columns=BASIC_COLUMNS,
        dataSource=DATA[:3],
        expandable={"expandedRowRender": {"function": "table.nestedTable"}, "defaultExpandedRowKeys": ["1"]},
        expandedRowKeys=["1"],
        pagination=False,
    )


def drag_sort_rows():
    rows = [
        {
            **row,
            "name": dac.Sortable(
                row["name"],
                sortableId=row["key"],
                index=index,
                group="table-drag-rows",
                data={"key": row["key"]},
                style={"cursor": "move", "minHeight": 24, "width": "100%"},
            ),
        }
        for index, row in enumerate(DATA[:5])
    ]
    return dac.DragDropProvider(
        dac.Table(id="table-drag-rows", columns=BASIC_COLUMNS, dataSource=rows, pagination=False),
        id="table-drag-rows-provider",
        eventTypes=["dragEnd"],
        pointerActivationDistance=10,
    )


def drag_sort_columns():
    columns = [
        {
            **column,
            "title": dac.Sortable(
                column["title"],
                sortableId=column["key"],
                index=index,
                group="table-drag-columns",
                data={"key": column["key"]},
                tag="span",
                style={"cursor": "move", "display": "block", "width": "100%"},
            ),
        }
        for index, column in enumerate(BASIC_COLUMNS)
    ]
    return dac.DragDropProvider(
        dac.Table(id="table-drag-columns", columns=columns, dataSource=DATA[:4], pagination=False),
        id="table-drag-columns-provider",
        eventTypes=["dragEnd"],
        pointerActivationDistance=10,
    )


def drag_handle_rows():
    columns = [
        {
            "title": "",
            "key": "sort",
            "width": 48,
            "dataIndex": "sort",
        },
        *BASIC_COLUMNS,
    ]
    rows = [
        {
            **row,
            "sort": dac.Sortable(
                sortableId=row["key"],
                index=index,
                group="table-drag-handle",
                data={"key": row["key"]},
                handle=dac.Icon(icon="holder-outlined", style={"color": "var(--ant-color-text-tertiary)"}),
                handleAriaLabel="拖拽排序",
                handleStyle={"border": 0, "background": "transparent", "padding": 0},
                style={"minHeight": 24, "width": "100%"},
            ),
        }
        for index, row in enumerate(DATA[:5])
    ]
    return dac.DragDropProvider(
        dac.Table(id="table-drag-handle", columns=columns, dataSource=rows, pagination=False),
        id="table-drag-handle-provider",
        eventTypes=["dragEnd"],
        pointerActivationDistance=10,
    )


def ellipsis():
    columns = [
        {"title": "姓名", "dataIndex": "name", "key": "name", "width": 120},
        {
            "title": "较长的住址列标题",
            "dataIndex": "address",
            "key": "address",
            "ellipsis": {"showTitle": True},
        },
    ]
    return dac.Table(
        columns=columns,
        dataSource=DATA[:4],
        tableLayout="fixed",
        pagination=False,
    )


def unified_column_config():
    return dac.Table(
        columns=BASIC_COLUMNS,
        column={"align": "center", "ellipsis": True},
        dataSource=DATA[:4],
        pagination=False,
    )


def custom_ellipsis_tooltip():
    return dac.Table(
        columns=[
            {"title": "姓名", "dataIndex": "name", "key": "name", "width": 100},
            {
                "title": "住址",
                "dataIndex": "address",
                "key": "address",
                "width": 180,
                "ellipsis": {"showTitle": False},
                "render": {"function": "table.renderTooltip"},
            },
        ],
        dataSource=DATA[:4],
        tableLayout="fixed",
        pagination=False,
    )


def custom_empty():
    return dac.Table(
        columns=BASIC_COLUMNS,
        dataSource=[],
        locale={"emptyText": "暂无用户数据"},
        pagination=False,
    )


def summary():
    return dac.Table(
        columns=[
            {"title": "项目", "dataIndex": "name", "key": "name"},
            {"title": "借款", "dataIndex": "borrow", "key": "borrow", "align": "right"},
            {"title": "还款", "dataIndex": "repayment", "key": "repayment", "align": "right"},
        ],
        dataSource=[
            {"key": "1", "name": "张三", "borrow": 10, "repayment": 5},
            {"key": "2", "name": "李四", "borrow": 20, "repayment": 10},
        ],
        pagination=False,
        summary=dac.TableSummary(
            dac.TableSummaryRow(
                [
                    dac.TableSummaryCell("合计", index=0),
                    dac.TableSummaryCell("30", index=1, align="right"),
                    dac.TableSummaryCell("15", index=2, align="right"),
                ]
            ),
            fixed="bottom",
        ),
    )


def virtual_list():
    rows = [{**DATA[index % len(DATA)], "key": str(index + 1)} for index in range(100)]
    return dac.Table(
        columns=BASIC_COLUMNS,
        dataSource=rows,
        virtual=True,
        scroll={"x": 700, "y": 300},
        pagination=False,
    )


def responsive():
    columns = [
        {"title": "姓名", "dataIndex": "name", "key": "name"},
        {"title": "年龄", "dataIndex": "age", "key": "age", "responsive": ["md"]},
        {
            "title": "住址",
            "dataIndex": "address",
            "key": "address",
            "responsive": ["lg"],
        },
    ]
    return dac.Table(columns=columns, dataSource=DATA[:4], pagination=False)


def pagination():
    top_options = [{"label": item, "value": item} for item in ("topStart", "topCenter", "topEnd", "none")]
    bottom_options = [{"label": item, "value": item} for item in ("bottomStart", "bottomCenter", "bottomEnd", "none")]
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Select(id="table-pagination-top", options=top_options, value="topStart", style={"width": 150}),
                    dac.Select(id="table-pagination-bottom", options=bottom_options, value="bottomEnd", style={"width": 150}),
                ]
            ),
            dac.Table(
                id="table-pagination-demo",
                columns=BASIC_COLUMNS,
                dataSource=DATA,
                pagination={"placement": ["topStart", "bottomEnd"], "pageSize": 3},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def sticky():
    return dac.Table(
        columns=BASIC_COLUMNS,
        dataSource=DATA,
        sticky={"offsetHeader": 0},
        scroll={"x": 700},
        pagination=False,
    )


def dynamic_settings():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Checkbox(id="table-dynamic-bordered", checked=False, children="边框"),
                    dac.Checkbox(id="table-dynamic-loading", checked=False, children="加载中"),
                    dac.Checkbox(id="table-dynamic-header", checked=True, children="表头"),
                    dac.Checkbox(id="table-dynamic-selection", checked=False, children="行选择"),
                    dac.Checkbox(id="table-dynamic-scroll", checked=False, children="纵向滚动"),
                    dac.Checkbox(id="table-dynamic-data", checked=True, children="数据"),
                    dac.RadioGroup(
                        id="table-dynamic-size",
                        options=["large", "medium", "small"],
                        value="large",
                        optionType="button",
                        style={"width": "fit-content"},
                    ),
                ],
                wrap=True,
                gap="middle",
                align="center",
            ),
            dac.Table(id="table-dynamic", columns=BASIC_COLUMNS, dataSource=DATA, pagination={"pageSize": 4}),
        ],
        vertical=True,
        gap="medium",
    )


def semantic_style():
    return dac.Table(
        bordered=True,
        columns=BASIC_COLUMNS,
        dataSource=DATA[:3],
        classNames={
            "root": "table-semantic-root",
            "header": {"cell": "table-semantic-cell"},
            "body": {"cell": "table-semantic-cell"},
        },
        styles={"function": "table.semanticStyles"},
        pagination=False,
    )


def dash_state():
    return dac.Flex(
        [
            dac.Table(
                id="table-state",
                columns=FULL_COLUMNS,
                dataSource=DATA,
                persistence=True,
                persisted_props=["selectedRowKeys", "expandedRowKeys"],
                persistence_type="local",
                rowSelection={"type": "checkbox"},
                selectedRowKeys=[],
                pagination={"pageSize": 3},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "paginationInfo=None\nfilters=None\nsorter=None\nselectedRowKeys=[]",
                            id="table-state-output",
                            className="m-0 overflow-auto rounded bg-[var(--ant-color-fill-quaternary)] p-3",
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
    )


SELECTION_TYPE_CALLBACK = """
@app.callback(
    Output("table-selection", "rowSelection"),
    Input("table-selection-type", "value"),
)
def update_table_selection_type(selection_type):
    return {"type": selection_type}
"""

SELECTION_CALLBACK = """
@app.callback(
    Output("table-selection-output", "code"),
    Input("table-selection", "selectedRowKeys"),
    Input("table-selection", "selectedRows"),
)
def show_table_selection(keys, rows):
    return f"selectedRowKeys={keys!r}\\nselectedRows={rows!r}"
"""

STATE_CALLBACK = """
@app.callback(
    Output("table-state-output", "code"),
    Input("table-state", "paginationInfo"),
    Input("table-state", "filters"),
    Input("table-state", "sorter"),
    Input("table-state", "selectedRowKeys"),
)
def show_table_state(pagination, filters, sorter, keys):
    return (
        f"paginationInfo={pagination!r}\\n"
        f"filters={filters!r}\\n"
        f"sorter={sorter!r}\\n"
        f"selectedRowKeys={keys!r}"
    )
"""

SELECTION_ACTION_CALLBACK = """
@app.callback(
    Output("table-selection-action-status", "children"),
    Input("table-selection-action", "selectedRowKeys"),
)
def show_table_selection_action(selected_keys):
    selected_keys = selected_keys or []
    return f"已选择 {len(selected_keys)} 项"


@app.callback(
    Output("table-selection-action", "selectedRowKeys"),
    Input("table-selection-reload", "n_clicks"),
    prevent_initial_call=True,
)
def clear_table_selection(_):
    return []
"""

CONTROLLED_CALLBACK = """
@app.callback(
    Output("table-controlled", "columns"),
    Input("table-controlled-sort", "n_clicks"),
    Input("table-controlled-filter", "n_clicks"),
    Input("table-controlled-clear", "n_clicks"),
)
def control_table_filter_sorter(_, __, ___):
    columns = [dict(column) for column in FULL_COLUMNS]
    if ctx.triggered_id == "table-controlled-sort":
        columns[1]["sortOrder"] = "descend"
    elif ctx.triggered_id == "table-controlled-filter":
        columns[2]["filteredValue"] = ["北京"]
    return columns
"""

REMOTE_CALLBACK = """
@app.callback(
    Output("table-remote", "dataSource"),
    Input("table-remote", "paginationInfo"),
    Input("table-remote-reload", "n_clicks"),
)
def load_remote_table(pagination, _):
    current = (pagination or {}).get("current", 1)
    page_size = (pagination or {}).get("pageSize", 3)
    start = (current - 1) * page_size
    return [
        {**DATA[index % len(DATA)], "key": str(index + 1)}
        for index in range(start, start + page_size)
    ]
"""

TREE_CALLBACK = """
@app.callback(
    Output("table-tree-data", "rowSelection"),
    Input("table-tree-check-strictly", "checked"),
)
def update_tree_selection(check_strictly):
    return {"type": "checkbox", "checkStrictly": check_strictly}
"""

HIDDEN_COLUMNS_CALLBACK = """
@app.callback(
    Output("table-hidden", "columns"),
    Input("table-hidden-control", "value"),
)
def update_hidden_columns(visible_keys):
    visible = set(visible_keys or [])
    return [{**column, "hidden": column["key"] not in visible} for column in BASIC_COLUMNS]
"""

EDITABLE_ROW_CALLBACK = """
@app.callback(
    Output("table-edit-row-name", "value"),
    Output("table-editable-row", "dataSource"),
    Input("table-edit-row-key", "value"),
    Input("table-edit-row-save", "n_clicks"),
    State("table-edit-row-name", "value"),
    State("table-editable-row", "dataSource"),
)
def update_editable_row(row_key, _, name, rows):
    rows = rows or []
    if ctx.triggered_id == "table-edit-row-save":
        updated = [{**row, "name": name if row["key"] == row_key else row["name"]} for row in rows]
        return name, updated
    selected = next((row for row in rows if row["key"] == row_key), None)
    return (selected or {}).get("name", ""), rows
"""

ROW_DND_CALLBACK = """
@app.callback(
    Output("table-drag-rows", "dataSource"),
    Input("table-drag-rows-provider", "dragEvent"),
    State("table-drag-rows", "dataSource"),
    prevent_initial_call=True,
)
def reorder_table_rows(event, rows):
    if not event or event.get("type") != "dragEnd" or event.get("canceled"):
        raise PreventUpdate
    source = event.get("source") or {}
    source_key = (source.get("data") or {}).get("key", source.get("id"))
    target_index = source.get("index")
    reordered = list(rows or [])
    source_index = next(
        (index for index, row in enumerate(reordered) if str(row.get("key")) == str(source_key)),
        None,
    )
    if source_index is None or not isinstance(target_index, int) or not (0 <= target_index < len(reordered)):
        raise PreventUpdate
    reordered.insert(target_index, reordered.pop(source_index))
    for index, row in enumerate(reordered):
        for value in row.values():
            if isinstance(value, dict) and value.get("type") == "Sortable":
                value["props"]["index"] = index
    return reordered
"""

COLUMN_DND_CALLBACK = """
@app.callback(
    Output("table-drag-columns", "columns"),
    Input("table-drag-columns-provider", "dragEvent"),
    State("table-drag-columns", "columns"),
    prevent_initial_call=True,
)
def reorder_table_columns(event, columns):
    if not event or event.get("type") != "dragEnd" or event.get("canceled"):
        raise PreventUpdate
    source = event.get("source") or {}
    source_key = (source.get("data") or {}).get("key", source.get("id"))
    target_index = source.get("index")
    reordered = [dict(column) for column in (columns or [])]
    source_index = next(
        (index for index, column in enumerate(reordered) if str(column.get("key")) == str(source_key)),
        None,
    )
    if source_index is None or not isinstance(target_index, int) or not (0 <= target_index < len(reordered)):
        raise PreventUpdate
    reordered.insert(target_index, reordered.pop(source_index))
    for index, column in enumerate(reordered):
        title = column.get("title")
        if isinstance(title, dict) and isinstance(title.get("props"), dict):
            title["props"]["index"] = index
    return reordered
"""

HANDLE_DND_CALLBACK = """
@app.callback(
    Output("table-drag-handle", "dataSource"),
    Input("table-drag-handle-provider", "dragEvent"),
    State("table-drag-handle", "dataSource"),
    prevent_initial_call=True,
)
def reorder_table_rows_with_handle(event, rows):
    if not event or event.get("type") != "dragEnd" or event.get("canceled"):
        raise PreventUpdate
    source = event.get("source") or {}
    source_key = (source.get("data") or {}).get("key", source.get("id"))
    target_index = source.get("index")
    reordered = list(rows or [])
    source_index = next(
        (index for index, row in enumerate(reordered) if str(row.get("key")) == str(source_key)),
        None,
    )
    if source_index is None or not isinstance(target_index, int) or not (0 <= target_index < len(reordered)):
        raise PreventUpdate
    reordered.insert(target_index, reordered.pop(source_index))
    for index, row in enumerate(reordered):
        for value in row.values():
            if isinstance(value, dict) and value.get("type") == "Sortable":
                value["props"]["index"] = index
    return reordered
"""

PAGINATION_CALLBACK = """
@app.callback(
    Output("table-pagination-demo", "pagination"),
    Input("table-pagination-top", "value"),
    Input("table-pagination-bottom", "value"),
)
def update_table_pagination(top, bottom):
    placement = [item for item in (top, bottom) if item != "none"]
    return {"placement": placement, "pageSize": 3}
"""

DYNAMIC_CALLBACK = """
@app.callback(
    Output("table-dynamic", "bordered"),
    Output("table-dynamic", "loading"),
    Output("table-dynamic", "showHeader"),
    Output("table-dynamic", "rowSelection"),
    Output("table-dynamic", "scroll"),
    Output("table-dynamic", "dataSource"),
    Output("table-dynamic", "size"),
    Input("table-dynamic-bordered", "checked"),
    Input("table-dynamic-loading", "checked"),
    Input("table-dynamic-header", "checked"),
    Input("table-dynamic-selection", "checked"),
    Input("table-dynamic-scroll", "checked"),
    Input("table-dynamic-data", "checked"),
    Input("table-dynamic-size", "value"),
)
def update_dynamic_table(bordered, loading, show_header, selection, y_scroll, has_data, size):
    return (
        bordered,
        loading,
        show_header,
        {"type": "checkbox"} if selection else None,
        {"y": 240} if y_scroll else None,
        DATA if has_data else [],
        size,
    )
"""

DEMOS = (
    DemoSpec("table-basic", "table", "基本用法", "简单的表格，最后一列展示操作。", basic, javascript=TABLE_RENDER_JS),
    DemoSpec(
        "table-column-components",
        "table",
        "声明式列组件",
        "使用 TableColumn 子组件配置排序、省略和响应式列。",
        column_components,
        javascript=TABLE_COMPARE_JS,
    ),
    DemoSpec(
        "table-row-selection",
        "table",
        "可选择",
        "第一列为联动选择框，可切换复选或单选模式。",
        row_selection,
        python_callback=SELECTION_TYPE_CALLBACK + "\n" + SELECTION_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "table-selection-actions",
        "table",
        "选择和操作",
        "选择后执行操作并清空受控选择项。",
        selection_actions,
        python_callback=SELECTION_ACTION_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "table-custom-selection",
        "table",
        "自定义选择项",
        "通过 rowSelection.selections 提供全部、奇数行和偶数行选择。",
        custom_selection,
    ),
    DemoSpec(
        "table-filter-sorter",
        "table",
        "筛选和排序",
        "列配置支持筛选菜单与命名排序函数。",
        filter_sorter,
        javascript=TABLE_COMPARE_JS,
    ),
    DemoSpec(
        "table-tree-filter",
        "table",
        "树型筛选菜单",
        "使用 filterMode='tree' 展示层级筛选菜单。",
        tree_filter,
        javascript=TABLE_FILTER_NAME_JS,
    ),
    DemoSpec(
        "table-filter-search",
        "table",
        "自定义筛选的搜索",
        "通过 filterSearch 自定义筛选项搜索。",
        filter_search,
        javascript=TABLE_FILTER_SEARCH_JS,
    ),
    DemoSpec(
        "table-multiple-sorter",
        "table",
        "多列排序",
        "使用 sorter.multiple 配置多列排序优先级。",
        multiple_sorter,
        javascript=TABLE_MULTI_SORT_JS,
    ),
    DemoSpec(
        "table-controlled-filter-sorter",
        "table",
        "可控的筛选和排序",
        "通过 Dash 回调控制 filteredValue 和 sortOrder。",
        controlled_filter_sorter,
        python_callback=CONTROLLED_CALLBACK,
        javascript=TABLE_COMPARE_JS,
        source="dash",
    ),
    DemoSpec(
        "table-custom-filter-dropdown",
        "table",
        "自定义筛选菜单",
        "通过列的 searchable 配置提供搜索、重置和高亮。",
        custom_filter_dropdown,
    ),
    DemoSpec(
        "table-remote-data",
        "table",
        "远程加载数据",
        "分页与刷新事件通过 Dash 回调加载当前页数据。",
        remote_data,
        python_callback=REMOTE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "table-size",
        "table",
        "紧凑型",
        "展示 medium 和 small 两种紧凑尺寸。",
        sizes,
    ),
    DemoSpec(
        "table-bordered",
        "table",
        "带边框",
        "显示列边框，标题直接使用 ReactNode，页脚使用命名函数读取当前页数据。",
        bordered,
        javascript=TABLE_BORDERED_JS,
    ),
    DemoSpec(
        "table-expand",
        "table",
        "可展开",
        "展开行内容由浏览器命名函数渲染，forceRender 会在首次展开前完成渲染，并同步 expandedRowKeys。",
        expandable,
        javascript=TABLE_EXPAND_JS,
    ),
    DemoSpec(
        "table-special-column-order",
        "table",
        "特殊列排序",
        "使用 type='expand' 和 type='selection' 控制展开列与选择列的显示顺序。",
        special_column_order,
        javascript=TABLE_EXPAND_JS,
    ),
    DemoSpec(
        "table-merged-cells",
        "table",
        "表格行/列合并",
        "通过 colSpan、rowSpan 和 onCell 合并单元格。",
        merged_cells,
        javascript=TABLE_MERGE_JS,
    ),
    DemoSpec(
        "table-tree",
        "table",
        "树形数据展示",
        "使用 children 展示树形数据，并控制父子选择联动。",
        tree_data,
        python_callback=TREE_CALLBACK,
        source="dash",
    ),
    DemoSpec("table-fixed-header", "table", "固定表头", "指定纵向滚动高度后固定表头。", fixed_header, wide=True),
    DemoSpec("table-auto-height", "table", "自动高度", "表格纵向滚动区域自动适配示例容器高度。", auto_height, wide=True),
    DemoSpec(
        "table-fixed-columns",
        "table",
        "固定列",
        "通过横向滚动和 fixed 固定首尾列。",
        fixed_columns,
        wide=True,
        javascript=TABLE_ACTION_JS,
    ),
    DemoSpec(
        "table-stacked-fixed-columns",
        "table",
        "堆叠固定列",
        "横向滚动时混合展示左右固定列。",
        stacked_fixed_columns,
        wide=True,
        javascript=TABLE_ACTION_JS,
    ),
    DemoSpec(
        "table-fixed-header-columns",
        "table",
        "固定头和列",
        "同时固定表头和首尾列。",
        fixed_header_columns,
        wide=True,
        javascript=TABLE_ACTION_JS,
    ),
    DemoSpec(
        "table-hidden-columns",
        "table",
        "隐藏列",
        "通过 hidden 配置和 Dash 回调切换列显示。",
        hidden_columns,
        python_callback=HIDDEN_COLUMNS_CALLBACK,
        source="dash",
    ),
    DemoSpec("table-grouping-columns", "table", "表头分组", "通过 columns.children 创建多级表头。", grouping_columns),
    DemoSpec("table-editable-cell", "table", "可编辑单元格", "通过列的 editable 配置直接编辑并写回表格数据。", editable_cells),
    DemoSpec(
        "table-editable-row",
        "table",
        "可编辑行",
        "选择一行并通过 Dash 回调保存修改。",
        editable_rows,
        python_callback=EDITABLE_ROW_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "table-nested",
        "table",
        "嵌套子表格",
        "展开行返回 namespace 形式的 Table 子组件。",
        nested_table,
        javascript=TABLE_NESTED_JS,
    ),
    DemoSpec(
        "table-drag-sort",
        "table",
        "拖拽排序",
        "使用 DragDropProvider 和 Sortable，通过 Dash 回调调整行顺序。",
        drag_sort_rows,
        python_callback=ROW_DND_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "table-column-drag-sort",
        "table",
        "列拖拽排序",
        "在列标题中直接使用 Sortable，并通过 Dash 回调调整列顺序。",
        drag_sort_columns,
        python_callback=COLUMN_DND_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "table-drag-handle",
        "table",
        "拖拽手柄列",
        "使用 Sortable.handle 作为拖拽手柄，并通过 Dash 回调调整行顺序。",
        drag_handle_rows,
        python_callback=HANDLE_DND_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec("table-ellipsis", "table", "单元格自动省略", "固定布局下省略超出列宽的文本。", ellipsis),
    DemoSpec(
        "table-column-config",
        "table",
        "统一列配置",
        "通过 Table.column 统一设置列对齐和省略属性。",
        unified_column_config,
    ),
    DemoSpec(
        "table-custom-ellipsis",
        "table",
        "自定义单元格省略提示",
        "关闭默认 title 并使用 Tooltip 展示完整内容。",
        custom_ellipsis_tooltip,
        javascript=TABLE_TOOLTIP_JS,
    ),
    DemoSpec("table-custom-empty", "table", "自定义空状态", "通过 locale.emptyText 自定义无数据提示。", custom_empty),
    DemoSpec("table-summary", "table", "总结栏", "使用 TableSummary 系列组件构造固定总结栏。", summary),
    DemoSpec("table-virtual", "table", "虚拟列表", "虚拟滚动适合展示大量固定高度数据。", virtual_list, wide=True),
    DemoSpec("table-responsive", "table", "响应式", "通过列 responsive 配置控制不同断点下的可见列。", responsive),
    DemoSpec(
        "table-pagination",
        "table",
        "分页设置",
        "通过 Dash 回调配置顶部和底部分页位置。",
        pagination,
        python_callback=PAGINATION_CALLBACK,
        source="dash",
    ),
    DemoSpec("table-sticky", "table", "粘性表头和滚动条", "sticky 可让表头随页面滚动保持可见。", sticky, wide=True),
    DemoSpec(
        "table-dynamic-settings",
        "table",
        "动态控制表格属性",
        "使用 Dash 控件动态组合表格属性。",
        dynamic_settings,
        python_callback=DYNAMIC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "table-style-class",
        "table",
        "自定义语义结构的样式和类",
        "classNames 使用对象，styles 使用命名函数并适配亮暗主题。",
        semantic_style,
        javascript=TABLE_STYLES_JS,
    ),
    DemoSpec(
        "table-dash-state",
        "table",
        "Dash 状态回调",
        "同时观察分页、筛选、排序和行选择状态。",
        dash_state,
        python_callback=STATE_CALLBACK,
        javascript=TABLE_COMPARE_JS,
        source="dash",
    ),
)


def _reorder_from_drag_event(event, items):
    if not event or event.get("type") != "dragEnd" or event.get("canceled"):
        raise PreventUpdate
    source = event.get("source") or {}
    source_key = (source.get("data") or {}).get("key", source.get("id"))
    target_index = source.get("index")
    reordered = list(items or [])
    source_index = next(
        (index for index, item in enumerate(reordered) if str(item.get("key")) == str(source_key)),
        None,
    )
    if source_index is None or not isinstance(target_index, int) or not (0 <= target_index < len(reordered)):
        raise PreventUpdate
    reordered.insert(target_index, reordered.pop(source_index))
    return reordered


def _update_row_sortable_indices(rows):
    for index, row in enumerate(rows):
        for value in row.values():
            if isinstance(value, dict) and value.get("type") == "Sortable":
                value["props"]["index"] = index
    return rows


def register_callbacks(app):  # noqa: C901
    @app.callback(Output("table-selection", "rowSelection"), Input("table-selection-type", "value"))
    def update_table_selection_type(selection_type):
        return {"type": selection_type}

    @app.callback(
        Output("table-selection-output", "code"),
        inputs={
            "keys": Input("table-selection", "selectedRowKeys"),
            "rows": Input("table-selection", "selectedRows"),
        },
    )
    def show_table_selection(keys, rows):
        return f"selectedRowKeys={keys!r}\nselectedRows={rows!r}"

    @app.callback(
        Output("table-selection-action-status", "children"),
        Input("table-selection-action", "selectedRowKeys"),
    )
    def show_table_selection_action(selected_keys):
        selected_keys = selected_keys or []
        return f"已选择 {len(selected_keys)} 项"

    @app.callback(
        Output("table-selection-action", "selectedRowKeys"),
        Input("table-selection-reload", "n_clicks"),
        prevent_initial_call=True,
    )
    def clear_table_selection(_):
        return []

    @app.callback(
        Output("table-controlled", "columns"),
        inputs={
            "_": Input("table-controlled-sort", "n_clicks"),
            "__": Input("table-controlled-filter", "n_clicks"),
            "___": Input("table-controlled-clear", "n_clicks"),
        },
    )
    def control_table_filter_sorter(_, __, ___):
        columns = [dict(column) for column in FULL_COLUMNS]
        if ctx.triggered_id == "table-controlled-sort":
            columns[1]["sortOrder"] = "descend"
        elif ctx.triggered_id == "table-controlled-filter":
            columns[2]["filteredValue"] = ["北京"]
        return columns

    @app.callback(
        Output("table-remote", "dataSource"),
        Input("table-remote", "paginationInfo"),
        Input("table-remote-reload", "n_clicks"),
    )
    def load_remote_table(pagination, _):
        current = (pagination or {}).get("current", 1)
        page_size = (pagination or {}).get("pageSize", 3)
        start = (current - 1) * page_size
        return [{**DATA[index % len(DATA)], "key": str(index + 1)} for index in range(start, start + page_size)]

    @app.callback(
        Output("table-tree-data", "rowSelection"),
        Input("table-tree-check-strictly", "checked"),
    )
    def update_tree_selection(check_strictly):
        return {"type": "checkbox", "checkStrictly": check_strictly}

    @app.callback(Output("table-hidden", "columns"), Input("table-hidden-control", "value"))
    def update_hidden_columns(visible_keys):
        visible = set(visible_keys or [])
        return [{**column, "hidden": column["key"] not in visible} for column in BASIC_COLUMNS]

    @app.callback(
        Output("table-edit-row-name", "value"),
        Output("table-editable-row", "dataSource"),
        inputs={
            "row_key": Input("table-edit-row-key", "value"),
            "_": Input("table-edit-row-save", "n_clicks"),
            "name": State("table-edit-row-name", "value"),
            "rows": State("table-editable-row", "dataSource"),
        },
    )
    def update_editable_row(row_key, _, name, rows):
        rows = rows or []
        if ctx.triggered_id == "table-edit-row-save":
            updated = [{**row, "name": name if row["key"] == row_key else row["name"]} for row in rows]
            return name, updated
        selected = next((row for row in rows if row["key"] == row_key), None)
        return (selected or {}).get("name", ""), rows

    @app.callback(
        Output("table-drag-rows", "dataSource"),
        Input("table-drag-rows-provider", "dragEvent"),
        State("table-drag-rows", "dataSource"),
        prevent_initial_call=True,
    )
    def reorder_table_rows(event, rows):
        return _update_row_sortable_indices(_reorder_from_drag_event(event, rows))

    @app.callback(
        Output("table-drag-columns", "columns"),
        Input("table-drag-columns-provider", "dragEvent"),
        State("table-drag-columns", "columns"),
        prevent_initial_call=True,
    )
    def reorder_table_columns(event, columns):
        reordered = [dict(column) for column in _reorder_from_drag_event(event, columns)]
        for index, column in enumerate(reordered):
            title = column.get("title")
            if isinstance(title, dict) and isinstance(title.get("props"), dict):
                title["props"]["index"] = index
        return reordered

    @app.callback(
        Output("table-drag-handle", "dataSource"),
        Input("table-drag-handle-provider", "dragEvent"),
        State("table-drag-handle", "dataSource"),
        prevent_initial_call=True,
    )
    def reorder_table_rows_with_handle(event, rows):
        return _update_row_sortable_indices(_reorder_from_drag_event(event, rows))

    @app.callback(
        Output("table-pagination-demo", "pagination"),
        Input("table-pagination-top", "value"),
        Input("table-pagination-bottom", "value"),
    )
    def update_table_pagination(top, bottom):
        return {"placement": [item for item in (top, bottom) if item != "none"], "pageSize": 3}

    @app.callback(
        Output("table-dynamic", "bordered"),
        Output("table-dynamic", "loading"),
        Output("table-dynamic", "showHeader"),
        Output("table-dynamic", "rowSelection"),
        Output("table-dynamic", "scroll"),
        Output("table-dynamic", "dataSource"),
        Output("table-dynamic", "size"),
        inputs={
            "bordered": Input("table-dynamic-bordered", "checked"),
            "loading": Input("table-dynamic-loading", "checked"),
            "show_header": Input("table-dynamic-header", "checked"),
            "selection": Input("table-dynamic-selection", "checked"),
            "y_scroll": Input("table-dynamic-scroll", "checked"),
            "has_data": Input("table-dynamic-data", "checked"),
            "size": Input("table-dynamic-size", "value"),
        },
    )
    def update_dynamic_table(bordered, loading, show_header, selection, y_scroll, has_data, size):
        return (
            bordered,
            loading,
            show_header,
            {"type": "checkbox"} if selection else None,
            {"y": 240} if y_scroll else None,
            DATA if has_data else [],
            size,
        )

    @app.callback(
        Output("table-state-output", "code"),
        inputs={
            "pagination": Input("table-state", "paginationInfo"),
            "filters": Input("table-state", "filters"),
            "sorter": Input("table-state", "sorter"),
            "keys": Input("table-state", "selectedRowKeys"),
        },
    )
    def show_table_state(pagination, filters, sorter, keys):
        return f"paginationInfo={pagination!r}\nfilters={filters!r}\nsorter={sorter!r}\nselectedRowKeys={keys!r}"
