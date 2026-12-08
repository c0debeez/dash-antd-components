from __future__ import annotations

import ast
from dataclasses import replace
from typing import Any, Literal, TypedDict

from dash import dcc, html

import dash_antd_components as dac

from ....utils.clientside_source import bundled_clientside_script
from ...spec import DemoSpec, referenced_names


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
            ("胡彦斌", 32, "北京市朝阳区湖底公园 1 号", ["热心", "开发工程师"]),
            ("胡彦祖", 42, "上海市静安区湖底公园 1 号", ["可爱"]),
            ("胡彦博", 32, "杭州市西湖区湖底公园 1 号", ["酷", "教师"]),
            ("胡彦杰", 32, "上海市浦东新区花园大道 2 号", ["工程师"]),
            ("胡彦凯", 18, "深圳市南山区湖底公园 1 号", ["设计师"]),
            ("胡彦安", 31, "成都市武侯区湖底公园 1 号", ["经理"]),
        ],
        start=1,
    )
]

BASIC_COLUMNS = [
    {"title": "姓名", "dataIndex": "name", "key": "name"},
    {"title": "年龄", "dataIndex": "age", "key": "age"},
    {"title": "住址", "dataIndex": "address", "key": "address"},
]
TABLE_DRAG_TRANSITION: dac.Sortable.Transition = {"duration": 150, "easing": "cubic-bezier(0.25, 1, 0.5, 1)", "idle": False}

HIDDEN_COLUMNS = [{"title": f"列 {index}", "dataIndex": "address", "key": str(index)} for index in range(1, 9)]


def generated_rows(length, *, increasing_age=False):
    return [
        {
            "key": str(index),
            "name": f"王明 {index}",
            "age": 32 + index if increasing_age else 32,
            "address": f"北京市朝阳区公园路 {index} 号",
        }
        for index in range(length)
    ]


def rich_rows(rows):
    return [
        {
            **row,
            "name": html.A(row["name"], href="#table-basic"),
            "tags": dac.Flex(
                [
                    dac.Tag(
                        tag,
                        color="volcano"
                        if tag == "可爱"
                        else "geekblue"
                        if tag in ("开发工程师", "工程师", "设计师")
                        else "green",
                    )
                    for tag in row.get("tags", [])
                ],
                gap="small",
                align="center",
                wrap=True,
            ),
            "action": dac.Space([html.A(["邀请 ", row["name"]]), html.A("删除")], size="medium"),
        }
        for row in rows
    ]


RICH_COLUMNS = [
    *BASIC_COLUMNS,
    {"title": "标签", "dataIndex": "tags", "key": "tags"},
    {"title": "操作", "dataIndex": "action", "key": "action"},
]

FULL_COLUMNS: list[dict[str, Any]] = [
    {
        "title": "姓名",
        "dataIndex": "name",
        "key": "name",
        "filters": [{"text": "胡彦", "value": "胡彦"}, {"text": "胡彦祖", "value": "胡彦祖"}],
        "onFilter": {"function": "table.filterName"},
        "sorter": {"function": "table.compareTextLength", "options": {"field": "name"}},
        "showSorterTooltip": {"target": "full-header"},
        "sortDirections": ["descend"],
    },
    {
        "title": "年龄",
        "dataIndex": "age",
        "key": "age",
        "width": 100,
        "sorter": {"function": "table.compareAge"},
        "defaultSortOrder": "descend",
    },
    {
        "title": "住址",
        "dataIndex": "address",
        "key": "address",
        "filters": [
            {"text": "北京", "value": "北京"},
            {"text": "上海", "value": "上海"},
        ],
        "onFilter": {"function": "table.filterAddress"},
    },
]

REMOTE_COLUMNS = [
    {"title": "姓名", "dataIndex": "name", "key": "name", "sorter": True, "width": "20%"},
    {
        "title": "性别",
        "dataIndex": "genderLabel",
        "key": "gender",
        "width": "20%",
        "filters": [{"text": "男", "value": "male"}, {"text": "女", "value": "female"}],
    },
    {"title": "邮箱", "dataIndex": "email", "key": "email"},
]


FILTER_DATA = [{**row, "name": name} for row, name in zip(DATA[:4], ("李明", "王晓明", "张伟", "王晓红"), strict=True)]

SCORE_DATA = [
    {"key": row["key"], "name": row["name"], "chinese": chinese, "math": math, "english": english}
    for row, (chinese, math, english) in zip(FILTER_DATA, [(98, 60, 70), (98, 66, 89), (98, 90, 70), (88, 99, 89)], strict=True)
]


def selection_config(selection_type="checkbox"):
    return {"type": selection_type, "getCheckboxProps": {"function": "table.checkboxProps"}}


def filter_columns(*, tree=False, searchable=False):
    return [
        {
            "title": "姓名",
            "dataIndex": "name",
            "key": "name",
            "filters": [
                {"text": "李明", "value": "李明"},
                {"text": "王", "value": "王"},
                {
                    "text": "其他",
                    "value": "其他",
                    "children": [
                        {"text": "张伟", "value": "张伟"},
                        {"text": "王晓红", "value": "王晓红"},
                    ],
                },
            ],
            "onFilter": {"function": "table.filterName"},
            **(
                {"filterMode": "tree", "filterSearch": True, "width": "30%"}
                if tree
                else {
                    "sorter": {"function": "table.compareTextLength", "options": {"field": "name"}},
                    "sortDirections": ["descend"],
                    "showSorterTooltip": {"target": "full-header"},
                }
            ),
        },
        {
            "title": "年龄",
            "dataIndex": "age",
            "key": "age",
            "sorter": {"function": "table.compareAge"},
            **({} if tree else {"defaultSortOrder": "descend"}),
        },
        {
            "title": "住址",
            "dataIndex": "address",
            "key": "address",
            "filters": [{"text": city, "value": city} for city in ("北京", "上海")],
            "onFilter": {"function": "table.filterAddress"},
            **({"filterSearch": True, "width": "40%"} if tree or searchable else {}),
        },
    ]


def sorted_score_rows(sorters):
    rows = list(SCORE_DATA)
    active = [item for item in (sorters if isinstance(sorters, list) else [sorters]) if item and item.get("order")]
    priorities = {"chinese": 3, "math": 2, "english": 1}
    for sorter in sorted(active, key=lambda item: priorities.get(item.get("columnKey"), 0)):
        field = sorter.get("columnKey")
        if field in priorities:
            rows.sort(key=lambda row: row[field], reverse=sorter["order"] == "descend")
    return rows


def controlled_columns(filters=None, sorter=None):
    filters = filters or {}
    sorter = sorter or {}
    return [
        {
            "title": title,
            "dataIndex": field,
            "key": field,
            "ellipsis": True,
            "sorter": (
                {"function": "table.compareAge"}
                if field == "age"
                else {"function": "table.compareTextLength", "options": {"field": field}}
            ),
            "sortOrder": sorter.get("order") if sorter.get("columnKey") == field else None,
            **(
                {
                    "filters": [{"text": value, "value": value} for value in values],
                    "filteredValue": filters.get(field),
                    "onFilter": {"function": "table.filterName"} if field == "name" else {"function": "table.filterAddress"},
                }
                if values
                else {}
            ),
        }
        for title, field, values in [
            ("姓名", "name", ["张", "王"]),
            ("年龄", "age", []),
            ("住址", "address", ["上海", "北京"]),
        ]
    ]


def remote_page(pagination=None, filters=None, sorter=None):
    rows = [
        {
            **row,
            "gender": "male" if index % 2 == 0 else "female",
            "genderLabel": "男" if index % 2 == 0 else "女",
            "email": f"user{index}@example.com",
        }
        for index, row in enumerate(generated_rows(100))
    ]
    gender = (filters or {}).get("gender")
    if gender:
        rows = [row for row in rows if row["gender"] in gender]
    if sorter and sorter.get("order"):
        rows.sort(key=lambda row: row["name"], reverse=sorter["order"] == "descend")
    page_size = max(1, int((pagination or {}).get("pageSize", 10)))
    current = max(1, min(int((pagination or {}).get("current", 1)), max(1, (len(rows) + page_size - 1) // page_size)))
    start = (current - 1) * page_size
    return rows[start : start + page_size], {"current": current, "pageSize": page_size, "total": len(rows)}


def expandable_rows():
    return [
        {
            **row,
            "key": str(index + 1),
            "description": f"姓名：{row['name']}；年龄：{row['age']}；住址：{row['address']}",
            "canExpand": index != 2,
            "action": html.A("删除"),
        }
        for index, row in enumerate([*DATA[:2], {**DATA[2], "name": "不可展开", "age": 29}, DATA[2]])
    ]


def cell_props(field):
    return {"function": "table.cellProps", "options": {"field": field}}


def fixed_column_definitions(*, stacked=False, short=False):
    return [
        {"title": "姓名", "dataIndex": "name", "key": "name", "fixed": "start", "width": 100},
        {
            "title": "年龄",
            "dataIndex": "age",
            "key": "age",
            "width": 100,
            **({} if stacked else {"fixed": "start", "sorter": True}),
        },
        *[
            {
                "title": f"列 {index}",
                "dataIndex": "address",
                "key": f"address-{index}",
                **({"fixed": "start"} if stacked and index == 1 else {}),
                **({"width": 150} if short and index <= 7 else {}),
            }
            for index in range(1, 9 if short else 21)
        ],
        {"title": "操作", "dataIndex": "action", "key": "action", "fixed": "end", "width": 100},
        *(
            [
                {"title": "操作 2", "dataIndex": "action", "key": "action-2", "width": 90},
                {"title": "操作 3", "dataIndex": "action", "key": "action-3", "width": 90, "fixed": "end"},
            ]
            if stacked
            else []
        ),
    ]


def cell_edit_rows(rows):
    return [
        {
            **row,
            "operation": dac.Popconfirm(
                dac.Button("删除", type="link"),
                id={"type": "table-cell-delete", "key": str(row["key"])},
                title="确定删除这一行吗？",
            ),
        }
        for row in rows
    ]


def row_edit_rows(rows, editing_key=None):
    rendered = []
    for row in rows:
        key = str(row["key"])
        editing = key == editing_key
        cells = {}
        if editing:
            for field in ("name", "age", "address"):
                control = dac.InputNumber if field == "age" else dac.Input
                cells[field] = control(id={"type": "table-row-input", "field": field, "key": key}, value=row[field])
            actions = [
                dac.Button("保存", id={"type": "table-row-save", "key": key}, type="link"),
                dac.Popconfirm(
                    dac.Button("取消", type="link"),
                    title="确定取消修改吗？",
                    id={"type": "table-row-cancel", "key": key},
                ),
            ]
        else:
            actions = [
                dac.Button("编辑", id={"type": "table-row-edit", "key": key}, type="link", disabled=editing_key is not None)
            ]
        rendered.append({**row, **cells, "operation": dac.Space(actions)})
    return rendered


def ellipsis_columns(*, tooltip=False):
    return [
        {**BASIC_COLUMNS[0], "width": 150},
        {**BASIC_COLUMNS[1], "width": 80},
        *[
            {
                "title": "很长很长的列标题" if index == 1 else f"住址 {index}",
                "dataIndex": f"address{index}",
                "key": f"address{index}",
                "ellipsis": {"showTitle": not tooltip},
            }
            for index in range(1, 5)
        ],
    ]


def ellipsis_rows(*, tooltip=False):
    rows = []
    for row in DATA[:3]:
        address = row["address"] + "（靠近地铁站，步行约十分钟可达，请从公园南门进入）"
        rows.append(
            {
                **row,
                **{
                    f"address{index}": dac.Tooltip(address, title=address, placement="topLeft") if tooltip else address
                    for index in range(1, 5)
                },
            }
        )
    return rows


def empty_columns(has_data):
    return [
        BASIC_COLUMNS[0],
        {
            **BASIC_COLUMNS[1],
            "filters": [{"text": "≥35", "value": "gte35"}, {"text": "<18", "value": "lt18"}] if has_data else [],
            "onFilter": {"function": "table.filterAgeRange"},
        },
        BASIC_COLUMNS[2],
    ]


def borrow_summary(rows):
    borrow = sum(row["borrow"] for row in rows)
    repayment = sum(row["repayment"] for row in rows)
    return dac.TableSummary(
        [
            dac.TableSummaryRow(
                [
                    dac.TableSummaryCell("合计", index=0),
                    dac.TableSummaryCell(dac.Text(str(borrow), type="danger"), index=1),
                    dac.TableSummaryCell(dac.Text(str(repayment)), index=2),
                ]
            ),
            dac.TableSummaryRow(
                [
                    dac.TableSummaryCell("余额", index=0),
                    dac.TableSummaryCell(dac.Text(str(borrow - repayment), type="danger"), index=1, colSpan=2),
                ]
            ),
        ]
    )


def virtual_rows(length):
    return [
        {
            "id": index,
            "firstName": f"小明 {index:x}",
            "lastName": "王",
            "age": 25 + index % 10,
            "group": f"分组 {index // 4}",
            "address1": f"北京市公园路 {index} 号",
            "address2": f"上海市公园路 {index} 号",
            "address3": f"杭州市公园路 {index} 号",
            "description": f"北京市公园路 {index} 号",
            "canExpand": index % 2 == 0,
            "cellProps": {
                "group": {"rowSpan": 4 if index % 4 == 0 else 0},
                "age": {"colSpan": 2 if index % 4 == 0 else 1},
                "address1": {"colSpan": 0 if index % 4 == 0 else 1},
            },
        }
        for index in range(length)
    ]


def virtual_columns(fixed=True, expanded=False):
    columns = [
        {"title": "编号", "dataIndex": "id", "key": "id", "width": 100},
        {"title": "名", "dataIndex": "firstName", "key": "firstName", "width": 120},
        {"title": "姓", "dataIndex": "lastName", "key": "lastName", "width": 120},
    ]
    if not fixed:
        return columns
    columns = [{**column, "fixed": "start"} for column in columns]
    columns.extend(
        [
            {
                "title": title,
                "dataIndex": field,
                "key": field,
                **({"width": width} if width else {}),
                **({"onCell": cell_props(field)} if not expanded and field in ("group", "age", "address1") else {}),
            }
            for title, field, width in [
                ("分组", "group", 120),
                ("年龄", "age", 100),
                ("住址 1", "address1", None),
                ("住址 2", "address2", None),
                ("住址 3", "address3", None),
            ]
        ]
    )
    columns.append(
        {"title": "操作", "key": "action", "width": 150, "fixed": "end", "render": {"function": "table.virtualActions"}}
    )
    return columns


def sticky_summary(fixed_top=False):
    return dac.TableSummary(
        dac.TableSummaryRow(
            [
                dac.TableSummaryCell(
                    dac.Switch(
                        id="table-sticky-top",
                        checked=fixed_top,
                        checkedChildren="固定在顶部",
                        unCheckedChildren="固定在顶部",
                    ),
                    index=0,
                    colSpan=2,
                ),
                dac.TableSummaryCell("滚动内容", index=2, colSpan=8),
                dac.TableSummaryCell("固定右侧", index=10),
            ]
        ),
        fixed="top" if fixed_top else "bottom",
    )


def dynamic_rows():
    return [
        {
            **row,
            "age": index * 10 + 2,
            "description": f"姓名：{row['name']}；住址：{row['address']}",
        }
        for index, row in enumerate(generated_rows(10))
    ]


def dynamic_columns(ellipsis=False, x_scroll="unset"):
    columns = [
        BASIC_COLUMNS[0],
        {**BASIC_COLUMNS[1], "sorter": {"function": "table.compareAge"}},
        {
            **BASIC_COLUMNS[2],
            "filters": [{"text": city, "value": city} for city in ("上海", "北京")],
            "onFilter": {"function": "table.filterAddress"},
        },
        {
            "title": "操作",
            "dataIndex": "action",
            "key": "action",
            "sorter": True,
            "render": {"function": "table.dynamicActions"},
        },
    ]
    columns = [
        {
            **column,
            "ellipsis": ellipsis,
            "shouldCellUpdate": {"function": "table.cellChanged", "options": {"field": column["dataIndex"]}},
        }
        for column in columns
    ]
    if x_scroll == "fixed":
        columns[0]["fixed"] = "start"
        columns[-1]["fixed"] = "end"
    return columns


def basic():
    return dac.Table(columns=RICH_COLUMNS, dataSource=rich_rows(DATA[:3]))


def column_definitions():
    rows = [{**row, "surname": row["name"][0], "givenName": row["name"][1:]} for row in DATA[:3]]
    return dac.Table(
        columns=[
            {
                "title": "姓名",
                "children": [
                    {"title": "姓", "dataIndex": "surname", "key": "surname"},
                    {"title": "名", "dataIndex": "givenName", "key": "givenName"},
                ],
            },
            *RICH_COLUMNS[1:],
        ],
        dataSource=rich_rows(rows),
    )


def row_selection():
    rows = [
        *DATA[:3],
        {"key": "4", "name": "禁用用户", "age": 99, "address": "杭州市西湖区湖底公园 2 号", "disabled": True},
    ]
    return dac.Flex(
        [
            dac.RadioGroup(
                id="table-selection-type",
                options=[{"label": "复选", "value": "checkbox"}, {"label": "单选", "value": "radio"}],
                value="checkbox",
                style={"width": "fit-content"},
            ),
            dac.Divider(),
            dac.Table(
                id="table-selection",
                columns=BASIC_COLUMNS,
                dataSource=rows,
                rowSelection=selection_config(),
                selectedRowKeys=[],
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "selectedRowKeys=[]\nselectedRows=[]",
                            id="table-selection-output",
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


def selection_actions():
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Button("重新加载", id="table-selection-reload", type="primary", disabled=True),
                    dac.Text("已选择 0 项", id="table-selection-action-status"),
                ]
            ),
            dac.Table(
                id="table-selection-action",
                columns=BASIC_COLUMNS,
                dataSource=generated_rows(46),
                rowSelection={"type": "checkbox"},
                selectedRowKeys=[],
            ),
        ],
        vertical=True,
        gap="medium",
    )


def custom_selection():
    return dac.Table(
        id="table-custom-selection",
        columns=BASIC_COLUMNS,
        dataSource=generated_rows(46),
        rowSelection={
            "type": "checkbox",
            "selections": [
                {"key": preset, "text": text, "preset": preset}
                for preset, text in [
                    ("all", "选择全部"),
                    ("invert", "反选当前页"),
                    ("none", "清空选择"),
                    ("odd", "选择奇数行"),
                    ("even", "选择偶数行"),
                ]
            ],
        },
        selectedRowKeys=[],
    )


def filter_sorter():
    return dac.Table(columns=filter_columns(), dataSource=FILTER_DATA, showSorterTooltip={"target": "sorter-icon"})


def tree_filter():
    return dac.Table(columns=filter_columns(tree=True), dataSource=FILTER_DATA)


def filter_search():
    return dac.Table(columns=filter_columns(tree=True, searchable=True), dataSource=FILTER_DATA)


def multiple_sorter():
    return dac.Table(
        id="table-multiple-sorter",
        columns=[
            BASIC_COLUMNS[0],
            *[
                {"title": title, "dataIndex": field, "key": field, "sorter": {"multiple": priority}}
                for title, field, priority in [
                    ("语文成绩", "chinese", 3),
                    ("数学成绩", "math", 2),
                    ("英语成绩", "english", 1),
                ]
            ],
        ],
        dataSource=sorted_score_rows(None),
    )


def controlled_filter_sorter():
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Button("按年龄降序", id="table-controlled-sort"),
                    dac.Button("清除筛选", id="table-controlled-filter"),
                    dac.Button("清除筛选和排序", id="table-controlled-clear"),
                ],
                wrap=True,
            ),
            dac.Table(id="table-controlled", columns=controlled_columns(), dataSource=FILTER_DATA),
        ],
        vertical=True,
        gap="medium",
    )


def custom_filter_dropdown():
    return dac.Table(
        id="table-custom-filter",
        columns=[
            {"title": "姓名", "dataIndex": "name", "key": "name", "width": "30%", "searchable": True},
            {"title": "年龄", "dataIndex": "age", "key": "age", "width": "20%", "searchable": True},
            {
                "title": "住址",
                "dataIndex": "address",
                "key": "address",
                "searchable": True,
                "sorter": {"function": "table.compareTextLength", "options": {"field": "address"}},
            },
        ],
        dataSource=FILTER_DATA,
    )


def remote_data():
    rows, page = remote_page()
    return dac.Flex(
        [
            dac.Button("重新加载", id="table-remote-reload", icon=dac.Icon(icon="reload-outlined")),
            dac.Table(
                id="table-remote",
                columns=REMOTE_COLUMNS,
                dataSource=rows,
                pagination=page,
                rowSelection={"preserveSelectedRowKeys": True},
                selectedRowKeys=[],
            ),
        ],
        vertical=True,
        gap="medium",
        align="flex-start",
    )


def sizes():
    return dac.Flex(
        [dac.Table(columns=BASIC_COLUMNS, dataSource=DATA[:3], size=size) for size in ("medium", "small")],
        vertical=True,
        gap="medium",
    )


def bordered():
    return dac.Table(
        bordered=True,
        title="表头",
        footer="表尾",
        columns=[
            BASIC_COLUMNS[0],
            {"title": "现金资产", "dataIndex": "money", "key": "money", "className": "column-money", "align": "right"},
            BASIC_COLUMNS[2],
        ],
        dataSource=[
            {**row, "name": html.A(row["name"]), "money": money}
            for row, money in zip(DATA[:3], ("￥300,000.00", "￥1,256,000.00", "￥120,000.00"), strict=True)
        ],
    )


def expandable():
    return dac.Table(
        id="table-expand",
        columns=[*BASIC_COLUMNS, {"title": "操作", "dataIndex": "action", "key": "action"}],
        dataSource=expandable_rows(),
        expandable={
            "expandedRowRender": {"function": "table.expandedRow"},
            "rowExpandable": {"function": "table.rowExpandable"},
        },
        expandedRowKeys=[],
    )


def expand_all():
    return dac.Table(
        id="table-expand-all",
        columns=BASIC_COLUMNS,
        dataSource=expandable_rows(),
        pagination={"pageSize": 3, "showSizeChanger": False},
        expandable={
            "expandedRowRender": {"function": "table.expandedRow"},
            "rowExpandable": {"function": "table.rowExpandable"},
            "showExpandAll": True,
        },
        expandedRowKeys=[],
    )


def special_column_order():
    return dac.Table(
        columns=[{"type": "expand"}, BASIC_COLUMNS[0], {"type": "selection"}, *BASIC_COLUMNS[1:]],
        dataSource=expandable_rows(),
        rowSelection={"type": "checkbox"},
        selectedRowKeys=[],
        expandable={"expandedRowRender": {"function": "table.expandedRow"}},
        expandedRowKeys=[],
    )


def merged_cells():
    rows = [
        {
            **row,
            "name": html.A(row["name"]),
            "tel": "0575-22098909",
            "phone": "18900010002",
            "cellProps": {
                "name": {"colSpan": 5 if index == 1 else 1},
                **(
                    {field: {"colSpan": 0} for field in ("age", "tel", "phone", "address")}
                    if index == 1
                    else {"tel": {"rowSpan": 2 if index == 3 else 0}}
                    if index in (3, 4)
                    else {}
                ),
            },
        }
        for index, row in enumerate(DATA[:5])
    ]
    return dac.Table(
        bordered=True,
        dataSource=rows,
        columns=[
            {"title": "行标题", "dataIndex": "key", "key": "key", "rowScope": "row"},
            *[
                {
                    "title": title,
                    "dataIndex": field,
                    "key": field,
                    "onCell": cell_props(field),
                    **({"colSpan": 2} if field == "tel" else {"colSpan": 0} if field == "phone" else {}),
                }
                for title, field in [
                    ("姓名", "name"),
                    ("年龄", "age"),
                    ("家庭电话", "tel"),
                    ("手机", "phone"),
                    ("住址", "address"),
                ]
            ],
        ],
    )


def tree_data():
    tree = [
        {
            "key": 1,
            "name": "胡建国",
            "age": 60,
            "address": "北京湖畔公园 1 号",
            "children": [
                {
                    "key": 11,
                    "name": "胡志强",
                    "age": 42,
                    "address": "北京湖畔公园 2 号",
                },
                {
                    "key": 12,
                    "name": "胡志远",
                    "age": 30,
                    "address": "北京湖畔公园 3 号",
                    "children": [{"key": 121, "name": "胡明", "age": 16, "address": "北京湖畔公园 3 号"}],
                },
                {
                    "key": 13,
                    "name": "李建国",
                    "age": 72,
                    "address": "上海湖畔公园 1 号",
                    "children": [
                        {
                            "key": 131,
                            "name": "李志强",
                            "age": 42,
                            "address": "上海湖畔公园 2 号",
                            "children": [
                                {"key": 1311, "name": "李明", "age": 25, "address": "上海湖畔公园 3 号"},
                                {"key": 1312, "name": "李华", "age": 18, "address": "上海湖畔公园 4 号"},
                            ],
                        }
                    ],
                },
            ],
        },
        {"key": 2, "name": "张伟", "age": 32, "address": "杭州湖畔公园 1 号"},
    ]
    return dac.Flex(
        [
            dac.Space(
                [dac.Text("严格选择（CheckStrictly）"), dac.Switch(id="table-tree-check-strictly", checked=False)],
                align="center",
            ),
            dac.Table(
                id="table-tree-data",
                columns=[
                    {"title": "姓名", "dataIndex": "name", "key": "name"},
                    {"title": "年龄", "dataIndex": "age", "key": "age", "width": "12%"},
                    {"title": "住址", "dataIndex": "address", "key": "address", "width": "30%"},
                ],
                dataSource=tree,
                rowSelection={"type": "checkbox", "checkStrictly": False},
                selectedRowKeys=[],
                expandable={},
                expandedRowKeys=[],
            ),
        ],
        vertical=True,
        gap="medium",
    )


def fixed_header():
    return dac.Table(
        columns=[{**column, **({"width": 150} if index < 2 else {})} for index, column in enumerate(BASIC_COLUMNS)],
        dataSource=generated_rows(100),
        scroll={"y": 275},
        pagination={"pageSize": 50},
    )


def auto_height_rows(length):
    return [{**row, "key": int(row["key"])} for row in generated_rows(length, increasing_age=True)]


def auto_height():
    return dac.Flex(
        [
            dac.Switch(
                id="table-auto-height-more",
                checked=True,
                checkedChildren="更多数据",
                unCheckedChildren="更多数据",
            ),
            html.Div(
                dac.Table(
                    id="table-auto-height-control",
                    columns=[
                        {"title": "姓名", "dataIndex": "name", "width": "20%"},
                        {"title": "年龄", "dataIndex": "age", "width": "20%"},
                        {"title": "住址", "dataIndex": "address", "width": "60%"},
                    ],
                    dataSource=auto_height_rows(30),
                    pagination={"pageSize": 10},
                    scroll={"y": "100%"},
                    style={"height": "100%"},
                    styles={
                        "section": {"display": "flex", "flexDirection": "column", "flex": 1, "minHeight": 0},
                        "pagination": {"root": {"flexShrink": 0}},
                    },
                    className=(
                        "[&>.ant-spin]:h-full "
                        "[&_.ant-spin-container]:flex [&_.ant-spin-container]:h-full [&_.ant-spin-container]:flex-col "
                        "[&_.ant-table]:flex [&_.ant-table]:min-h-0 [&_.ant-table]:flex-1 [&_.ant-table]:flex-col "
                        "[&_.ant-table-header]:shrink-0 "
                        "[&_.ant-table-body]:min-h-0 [&_.ant-table-body]:flex-1 [&_.ant-table-body]:max-h-none!"
                    ),
                ),
                id="table-auto-height-container",
                style={
                    "height": 400,
                    "boxSizing": "border-box",
                    "background": "rgba(140,140,140,0.03)",
                    "padding": 16,
                    "alignSelf": "stretch",
                },
            ),
        ],
        vertical=True,
        gap="middle",
        align="start",
    )


def fixed_columns():
    return dac.Table(
        columns=fixed_column_definitions(),
        dataSource=action_rows(DATA[:2]),
        scroll={"x": "max-content"},
        pagination=False,
    )


def action_rows(rows):
    return [{**row, "action": html.A("操作", href="#table-fixed-columns")} for row in rows]


def stacked_fixed_columns():
    return dac.Table(
        bordered=True,
        columns=fixed_column_definitions(stacked=True),
        dataSource=action_rows(DATA[:2]),
        scroll={"x": "max-content"},
        pagination=False,
    )


def fixed_header_columns():
    return dac.Table(
        columns=fixed_column_definitions(),
        dataSource=action_rows(generated_rows(100)),
        scroll={"x": "max-content", "y": 275},
    )


def hidden_columns():
    return dac.Flex(
        [
            dac.Divider("显示的列"),
            dac.CheckboxGroup(
                id="table-hidden-control",
                options=[{"label": item["title"], "value": item["key"]} for item in HIDDEN_COLUMNS],
                value=[item["key"] for item in HIDDEN_COLUMNS],
            ),
            dac.Table(id="table-hidden", columns=HIDDEN_COLUMNS, dataSource=DATA[:2]),
        ],
        vertical=True,
        gap="medium",
    )


def grouping_columns():
    rows = [
        {
            **row,
            "age": index + 1,
            "street": "公园路",
            "building": "C 栋",
            "number": 2035,
            "companyAddress": "湖滨路 42 号",
            "companyName": "湖滨科技有限公司",
            "gender": "男",
        }
        for index, row in enumerate(generated_rows(100))
    ]
    return dac.Table(
        columns=[
            {
                **BASIC_COLUMNS[0],
                "width": 100,
                "fixed": "start",
                "filters": [{"text": "王", "value": "王"}, {"text": "李", "value": "李"}],
                "onFilter": {"function": "table.filterName"},
            },
            {
                "title": "其他信息",
                "children": [
                    {**BASIC_COLUMNS[1], "width": 150, "sorter": {"function": "table.compareAge"}},
                    {
                        "title": "住址",
                        "children": [
                            {"title": "街道", "dataIndex": "street", "key": "street", "width": 150},
                            {
                                "title": "街区",
                                "children": [
                                    {"title": "楼栋", "dataIndex": "building", "key": "building", "width": 100},
                                    {"title": "门牌号", "dataIndex": "number", "key": "number", "width": 100},
                                ],
                            },
                        ],
                    },
                ],
            },
            {
                "title": "公司",
                "children": [
                    {"title": "公司地址", "dataIndex": "companyAddress", "key": "companyAddress", "width": 200},
                    {"title": "公司名称", "dataIndex": "companyName", "key": "companyName"},
                ],
            },
            {"title": "性别", "dataIndex": "gender", "key": "gender", "width": 80, "fixed": "end"},
        ],
        dataSource=rows,
        bordered=True,
        size="medium",
        scroll={"x": "calc(700px + 50%)", "y": 235},
    )


def editable_cells():
    rows = generated_rows(2)
    return dac.Flex(
        [
            dcc.Store(id="table-cell-next-key", data=2),
            dac.Button("新增一行", id="table-cell-add", type="primary"),
            dac.Table(
                id="table-editable-cell",
                bordered=True,
                style={"width": "100%"},
                tableLayout="fixed",
                columns=[
                    {
                        **BASIC_COLUMNS[0],
                        "width": "30%",
                        "editable": {"saveOnBlur": True, "requiredMessage": "请输入姓名。"},
                    },
                    {**BASIC_COLUMNS[1], "width": "15%"},
                    {**BASIC_COLUMNS[2], "width": "35%"},
                    {"title": "操作", "dataIndex": "operation", "key": "operation", "width": "20%"},
                ],
                dataSource=cell_edit_rows(rows),
            ),
            dac.Text("点击姓名单元格进行编辑，按回车或移出焦点保存；空姓名不会保存。", type="secondary"),
        ],
        vertical=True,
        gap="small",
        align="start",
    )


def editable_rows():
    rows = generated_rows(100)
    return dac.Flex(
        [
            dcc.Store(id="table-row-records", data=rows),
            dcc.Store(id="table-row-editing", data=None),
            dac.Table(
                id="table-editable-row",
                bordered=True,
                columns=[{**column, "width": width} for column, width in zip(BASIC_COLUMNS, ("25%", "15%", "40%"), strict=True)]
                + [{"title": "操作", "dataIndex": "operation", "key": "operation"}],
                dataSource=row_edit_rows(rows),
            ),
            dac.Text(id="table-row-error", type="danger", role="alert"),
        ],
        vertical=True,
        gap="small",
    )


def nested_table():
    child_rows = [
        {
            "key": str(index),
            "date": "2026-08-01 23:12:00",
            "name": "生产环境应用",
            "status": dac.Badge(status="success", text="已完成"),
            "upgrade": "已升级：56",
            "operation": dac.Space(
                [
                    html.A("暂停"),
                    html.A("停止"),
                    dac.Dropdown(
                        html.A(["更多", dac.Icon(icon="down-outlined")]),
                        menu={"items": [{"key": "1", "label": "操作 1"}, {"key": "2", "label": "操作 2"}]},
                    ),
                ],
                size="medium",
            ),
        }
        for index in range(3)
    ]
    child = dac.Table(
        columns=[
            {"title": title, "dataIndex": field, "key": field}
            for title, field in [
                ("日期", "date"),
                ("名称", "name"),
                ("状态", "status"),
                ("升级状态", "upgrade"),
                ("操作", "operation"),
            ]
        ],
        dataSource=child_rows,
        pagination=False,
    )
    rows = [
        {
            "key": str(index),
            "name": "屏幕应用",
            "platform": "iOS",
            "version": "10.3.4.5654",
            "upgradeNum": 500,
            "creator": "张伟",
            "createdAt": "2026-08-01 23:12:00",
            "operation": html.A("发布"),
            "expandedContent": child,
        }
        for index in range(3)
    ]
    columns = [
        {"title": title, "dataIndex": field, "key": field}
        for title, field in [
            ("名称", "name"),
            ("平台", "platform"),
            ("版本", "version"),
            ("升级次数", "upgradeNum"),
            ("创建人", "creator"),
            ("日期", "createdAt"),
            ("操作", "operation"),
        ]
    ]
    return dac.Flex(
        [
            dac.Table(
                columns=columns,
                dataSource=rows,
                size=size,
                expandedRowKeys=["0"],
                expandable={"expandedRowRender": {"function": "table.expandedContent"}},
            )
            for size in ("large", "medium", "small")
        ],
        vertical=True,
        gap="medium",
    )


def drag_sort_rows():
    rows = [
        {
            **row,
            "name": dac.Sortable(
                row["name"],
                sortableId=row["key"],
                index=index,
                elementSelector="tr",
                group="table-drag-rows",
                publishState=False,
                data={"key": row["key"]},
                style={"cursor": "move", "minHeight": 24, "width": "100%"},
                transition=TABLE_DRAG_TRANSITION,
            ),
        }
        for index, row in enumerate(DATA[:3])
    ]
    return dac.DragDropProvider(
        dac.Table(
            id="table-drag-rows",
            className="table-drag-rows-demo",
            rowKey="key",
            columns=BASIC_COLUMNS,
            dataSource=rows,
            pagination=False,
        ),
        id="table-drag-rows-provider",
        publishState=False,
        pointerActivationDistance=1,
        axis="vertical",
    )


def drag_sort_columns():
    columns = [
        {"title": title, "dataIndex": field, "key": field}
        for title, field in [
            ("姓名", "name"),
            ("性别", "genderLabel"),
            ("年龄", "age"),
            ("邮箱", "email"),
            ("住址", "address"),
        ]
    ]
    sortable_columns = [
        {
            **column,
            "title": dac.Sortable(
                column["title"],
                sortableId=column["key"],
                index=index,
                elementSelector="th",
                group="table-drag-columns",
                publishState=False,
                data={"key": column["key"]},
                tag="span",
                style={"cursor": "move", "display": "block", "width": "100%"},
                transition=TABLE_DRAG_TRANSITION,
            ),
        }
        for index, column in enumerate(columns)
    ]
    return dac.DragDropProvider(
        dac.Table(
            id="table-drag-columns",
            className="table-drag-columns-demo",
            rowKey="key",
            columns=sortable_columns,
            dataSource=[
                {
                    **row,
                    "gender": "male" if index % 2 == 0 else "female",
                    "genderLabel": "男" if index % 2 == 0 else "女",
                    "email": f"user{index}@example.com",
                }
                for index, row in enumerate(DATA)
            ],
            pagination=False,
        ),
        id="table-drag-columns-provider",
        publishState=False,
        pointerActivationDistance=1,
        axis="horizontal",
    )


def drag_handle_rows():
    columns = [
        {
            "title": "",
            "key": "sort",
            "width": 80,
            "dataIndex": "sort",
            "align": "center",
        },
        *BASIC_COLUMNS,
    ]
    rows = [
        {
            **row,
            "sort": dac.Sortable(
                sortableId=row["key"],
                index=index,
                elementSelector="tr",
                group="table-drag-handle",
                publishState=False,
                data={"key": row["key"]},
                tag="button",
                handle=dac.Icon(icon="holder-outlined", style={"color": "var(--ant-color-text-tertiary)"}),
                handleAriaLabel="拖拽排序",
                handleClassName="table-drag-handle-control",
                handleStyle={"width": 24, "height": 24, "padding": 0, "border": 0, "cursor": "move"},
                transition=TABLE_DRAG_TRANSITION,
            ),
        }
        for index, row in enumerate(DATA[:3])
    ]
    return dac.DragDropProvider(
        dac.Table(
            id="table-drag-handle",
            className="table-drag-handle-demo",
            rowKey="key",
            columns=columns,
            dataSource=rows,
            pagination=False,
        ),
        id="table-drag-handle-provider",
        publishState=False,
        pointerActivationDistance=1,
        axis="vertical",
    )


def ellipsis():
    return dac.Table(columns=ellipsis_columns(), dataSource=ellipsis_rows(), tableLayout="fixed")


def unified_column_config():
    return dac.Table(
        columns=[
            {**BASIC_COLUMNS[0], "width": 140},
            {"title": "说明", "dataIndex": "description", "key": "description", "width": 180},
            {**BASIC_COLUMNS[2], "align": "left", "width": 220},
        ],
        column={"align": "center", "ellipsis": True},
        pagination=False,
        dataSource=[
            {**DATA[0], "description": "在表格上统一设置列属性，避免重复配置。"},
            {**DATA[1], "description": "单列仍然可以覆盖默认对齐方式等共享属性。"},
        ],
    )


def custom_ellipsis_tooltip():
    return dac.Table(columns=ellipsis_columns(tooltip=True), dataSource=ellipsis_rows(tooltip=True), tableLayout="fixed")


def custom_empty():
    return dac.Flex(
        [
            dac.Button("切换数据", id="table-empty-toggle", type="primary"),
            dac.ConfigProvider(
                dac.Table(
                    id="table-empty",
                    columns=empty_columns(True),
                    dataSource=generated_rows(5, increasing_age=True),
                    bordered=True,
                    locale={"emptyText": dac.Empty(description="暂无数据，请点击上方按钮重新加载。")},
                ),
                renderEmpty={"function": "table.filterEmpty"},
            ),
        ],
        vertical=True,
        gap="small",
    )


def summary():
    rows = [
        {**row, "borrow": borrow, "repayment": repayment}
        for row, (borrow, repayment) in zip(FILTER_DATA, [(10, 33), (100, 0), (10, 10), (75, 45)], strict=True)
    ]
    return dac.Flex(
        [
            dac.Table(
                bordered=True,
                pagination=False,
                dataSource=rows,
                columns=[
                    BASIC_COLUMNS[0],
                    {"title": "借款", "dataIndex": "borrow", "key": "borrow"},
                    {"title": "还款", "dataIndex": "repayment", "key": "repayment"},
                ],
                summary=borrow_summary(rows),
            ),
            dac.Table(
                columns=[
                    {**BASIC_COLUMNS[0], "fixed": "start", "width": 100},
                    {"title": "说明", "dataIndex": "description", "key": "description"},
                ],
                dataSource=[{**row, "description": "凡事有始必有终。"} for row in generated_rows(20)],
                pagination=False,
                scroll={"x": 2000, "y": 500},
                bordered=True,
                summary=dac.TableSummary(
                    dac.TableSummaryRow(
                        [
                            dac.TableSummaryCell("总结", index=0),
                            dac.TableSummaryCell("这是固定的总结栏。", index=1),
                        ]
                    ),
                    fixed="bottom",
                ),
            ),
        ],
        vertical=True,
        gap="small",
    )


def virtual_list():
    return dac.Flex(
        [
            dac.Space(
                [
                    *[
                        dac.Switch(id=f"table-virtual-{name}", checked=checked, checkedChildren=label, unCheckedChildren=label)
                        for name, label, checked in [
                            ("bordered", "边框", True),
                            ("fixed", "固定列", True),
                            ("expanded", "可展开", False),
                            ("empty", "空数据", False),
                        ]
                    ],
                    dac.Segmented(
                        id="table-virtual-count",
                        value=10000,
                        options=[
                            {"label": "无", "value": 0},
                            {"label": "少量", "value": 4},
                            {"label": "大量", "value": 10000},
                        ],
                    ),
                    dac.Button("滚动到第 1000 行", id="table-virtual-scroll"),
                ],
                wrap=True,
            ),
            dac.Table(
                id="table-virtual",
                columns=virtual_columns(),
                dataSource=virtual_rows(4),
                rowKey="id",
                bordered=True,
                virtual=True,
                scroll={"x": 2000, "y": 400},
                pagination=False,
                rowSelection={"type": "radio", "columnWidth": 48},
                selectedRowKeys=[],
            ),
        ],
        vertical=True,
        gap="medium",
    )


def responsive():
    return dac.Table(
        columns=[
            BASIC_COLUMNS[0],
            {**BASIC_COLUMNS[1], "responsive": ["md"]},
            {**BASIC_COLUMNS[2], "responsive": ["lg"]},
        ],
        dataSource=DATA[:3],
    )


def pagination():
    return dac.Flex(
        [
            dac.RadioGroup(id="table-pagination-top", options=["topStart", "topCenter", "topEnd", "none"], value="topStart"),
            dac.RadioGroup(
                id="table-pagination-bottom",
                options=["bottomStart", "bottomCenter", "bottomEnd", "none"],
                value="bottomEnd",
            ),
            dac.Table(
                id="table-pagination-demo",
                columns=RICH_COLUMNS,
                dataSource=rich_rows(DATA[:3]),
                pagination={"placement": ["topStart", "bottomEnd"]},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def sticky():
    return dac.Table(
        id="table-sticky",
        columns=fixed_column_definitions(short=True),
        dataSource=action_rows(generated_rows(100)),
        sticky={"offsetHeader": 64},
        scroll={"x": 1500},
        summary=sticky_summary(),
    )


def dynamic_settings():
    switches = [
        ("bordered", "边框", False),
        ("loading", "加载中", False),
        ("title", "标题", False),
        ("header", "表头", True),
        ("footer", "页脚", True),
        ("expandable", "可展开", True),
        ("selection", "行选择", True),
        ("scroll", "固定表头", False),
        ("data", "数据", True),
        ("ellipsis", "省略文本", False),
    ]
    choices = [
        ("size", "尺寸", ["large", "medium", "small"], "large"),
        ("x-scroll", "横向滚动", ["unset", "scroll", "fixed"], "unset"),
        ("layout", "表格布局", ["unset", "fixed"], "unset"),
        ("top", "顶部分页", ["topStart", "topCenter", "topEnd", "none"], "none"),
        ("bottom", "底部分页", ["bottomStart", "bottomCenter", "bottomEnd", "none"], "bottomEnd"),
    ]
    return dac.Flex(
        [
            dac.Form(
                [
                    dac.FormItem(dac.Switch(id=f"table-dynamic-{name}", checked=value), label=label)
                    for name, label, value in switches
                ]
                + [
                    dac.FormItem(
                        dac.RadioGroup(id=f"table-dynamic-{name}", options=options, value=value, optionType="button"),
                        label=label,
                    )
                    for name, label, options, value in choices
                ],
                layout="inline",
                className="flex flex-wrap items-center gap-y-2 mb-4",
            ),
            dac.Table(
                id="table-dynamic",
                columns=dynamic_columns(),
                dataSource=dynamic_rows(),
                expandable={"expandedRowRender": {"function": "table.expandedRow"}},
                expandedRowKeys=[],
                rowSelection={"type": "checkbox"},
                selectedRowKeys=[],
                footer="这里是页脚",
                pagination={"placement": ["none", "bottomEnd"]},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def semantic_style():
    rows = [{**row, "description": f"姓名：{row['name']}；住址：{row['address']}"} for row in DATA[:4]]
    columns = [*BASIC_COLUMNS, {"title": "说明", "dataIndex": "description", "key": "description"}]
    object_styles = {
        "root": {"padding": 10, "borderRadius": 8},
        "pagination": {"root": {"padding": 10}},
        "body": {
            "row": {"outline": "1px dashed var(--ant-color-border-secondary)"},
            "cell": {"outline": "1px dashed var(--ant-color-border-secondary)"},
        },
    }
    medium_styles = {
        "root": {"borderRadius": 8, "boxShadow": "var(--ant-box-shadow-secondary)"},
        "title": {
            "backgroundImage": "linear-gradient(90deg, #6a5acd, #836fff)",
            "color": "#fff",
            "fontSize": "1.25rem",
            "fontWeight": 600,
            "padding": "12px 16px",
        },
        "footer": {"color": "var(--ant-color-text-secondary)"},
        "header": {
            "cell": {
                "fontWeight": 600,
                "fontSize": "0.95rem",
                "padding": "12px 16px",
                "color": "var(--ant-color-primary)",
                "borderBottom": "1px solid var(--ant-color-border-secondary)",
            }
        },
        "pagination": {"root": {"padding": 10}, "item": {"color": "var(--ant-color-primary)"}},
    }
    variants: list[tuple[Literal["small", "medium", "large"], dict[str, Any], str, str]] = [
        ("small", object_styles, "对象样式", "对象样式页脚"),
        ("medium", medium_styles, "按尺寸配置样式", "按尺寸配置样式页脚"),
    ]
    return dac.Flex(
        [
            dac.Table(
                columns=columns,
                dataSource=rows,
                size=size,
                pagination={"pageSize": 3, "simple": True},
                classNames={"root": "rounded-xl shadow-lg"},
                styles=styles,
                title=title,
                footer=footer,
                **({"virtual": True, "scroll": {"x": 900, "y": 300}} if size == "small" else {}),
            )
            for size, styles, title, footer in variants
        ],
        vertical=True,
        gap="medium",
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
                        "children": dac.Highlight(
                            "paginationInfo=None\nfilters=None\nsorter=None\nselectedRowKeys=[]",
                            id="table-state-output",
                            className="m-0 overflow-auto rounded bg-[var(--ant-color-fill-quaternary)] p-3",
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


TABLE_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.compareAge = function (left, right) {
    return Number(left.age || 0) - Number(right.age || 0);
};

dacfuncs.table.compareTextLength = function (left, right, sortOrder, options) {
    return String(left[options.field] || "").length - String(right[options.field] || "").length;
};

dacfuncs.table.filterName = function (value, record) {
    return String(record.name || "").includes(String(value));
};

dacfuncs.table.filterAddress = function (value, record) {
    return String(record.address || "").startsWith(String(value));
};

dacfuncs.table.checkboxProps = function (record) {
    return { disabled: Boolean(record.disabled), name: String(record.name || "") };
};

dacfuncs.table.expandedRow = function (record) {
    return React.createElement("p", { style: { margin: 0 } }, record.description);
};

dacfuncs.table.rowExpandable = function (record) {
    return Boolean(record.canExpand);
};

dacfuncs.table.cellProps = function (record, index, options) {
    return (record.cellProps && record.cellProps[options.field]) || {};
};

dacfuncs.table.expandedContent = function (record) {
    return record.expandedContent;
};

dacfuncs.table.filterAgeRange = function (value, record) {
    return value === "gte35" ? record.age >= 35 : record.age < 18;
};

dacfuncs.table.filterEmpty = function (componentName) {
    if (componentName === "Table.filter") {
        return React.createElement(window.dash_antd_components.Empty, {
            image: "simple", description: "暂无筛选项"
        });
    }
};

dacfuncs.table.virtualActions = function () {
    return React.createElement(
        window.dash_antd_components.Space, null,
        React.createElement("a", null, "操作 1"),
        React.createElement("a", null, "操作 2")
    );
};

dacfuncs.table.cellChanged = function (record, previous, options) {
    return record[options.field] !== previous[options.field];
};

dacfuncs.table.dynamicActions = function () {
    return React.createElement(
        window.dash_antd_components.Space, { size: "medium" },
        React.createElement("a", null, "删除"),
        React.createElement("a", null, "更多操作",
            React.createElement(window.dash_antd_components.Icon, { icon: "down-outlined" }))
    );
};
"""
TABLE_DRAG_ROWS_JS = bundled_clientside_script("dnd-sort-order.js") + "\n" + bundled_clientside_script("table-drag-rows.js")
TABLE_DRAG_ROWS_CALLBACK = """
app.clientside_callback(
    ClientsideFunction(namespace="docs", function_name="reorderTableRows"),
    Output("table-drag-rows", "dataSource"),
    Input("table-drag-rows-provider", "dragEvent"),
    State("table-drag-rows", "dataSource"),
    prevent_initial_call=True,
)
"""
TABLE_DRAG_HANDLE_CALLBACK = """
app.clientside_callback(
    ClientsideFunction(namespace="docs", function_name="reorderTableRows"),
    Output("table-drag-handle", "dataSource"),
    Input("table-drag-handle-provider", "dragEvent"),
    State("table-drag-handle", "dataSource"),
    prevent_initial_call=True,
)
"""


def callback_source(*names):
    import ast
    import textwrap
    from pathlib import Path

    class StandaloneCallback(ast.NodeTransformer):
        def visit_Call(self, node: ast.Call) -> ast.AST:
            transformed = self.generic_visit(node)
            if (
                isinstance(transformed, ast.Call)
                and isinstance(transformed.func, ast.Name)
                and transformed.func.id == "localized"
            ):
                return transformed.args[0]
            return transformed

        def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:
            node.args.args = [arg for arg in node.args.args if arg.arg != "preferences"]
            for decorator in node.decorator_list:
                if not isinstance(decorator, ast.Call):
                    continue
                decorator.args = [
                    arg
                    for arg in decorator.args
                    if not (
                        isinstance(arg, ast.Call)
                        and isinstance(arg.func, ast.Name)
                        and arg.func.id == "State"
                        and isinstance(arg.args[0], ast.Constant)
                        and arg.args[0].value == "preferences"
                    )
                ]
            return self.generic_visit(node)

    source = (Path(__file__).parents[3] / "callbacks/data_display/table.py").read_text()
    register = next(
        node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name == "register_callbacks"
    )
    callbacks = {node.name: node for node in register.body if isinstance(node, ast.FunctionDef)}
    snippets = ["from dash import ALL, Input, Output, State, ctx, no_update\nfrom dash.exceptions import PreventUpdate"]
    for name in names:
        callback = StandaloneCallback().visit(callbacks[name])
        snippets.append(textwrap.dedent(ast.unparse(ast.fix_missing_locations(callback))))
    return "\n\n".join(snippets)


DEMOS = (
    DemoSpec(
        "table-basic",
        "table",
        "基本用法",
        "简单的表格，最后一列展示操作。",
        basic,
    ),
    DemoSpec(
        "table-column-components",
        "table",
        "JSX 风格的 API",
        "使用 columns.children 定义姓名分组列，并直接传入标签和操作组件。",
        column_definitions,
    ),
    DemoSpec(
        "table-row-selection",
        "table",
        "可选择",
        "切换复选或单选模式，通过 getCheckboxProps 禁用指定行，并观察选择结果。",
        row_selection,
        python_callback=callback_source("update_table_selection_type", "show_table_selection"),
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-selection-actions",
        "table",
        "选择和操作",
        "选择行后启用重新加载按钮，操作期间显示加载状态，完成后清空选择。",
        selection_actions,
        python_callback=callback_source("show_table_selection_action", "clear_table_selection"),
    ),
    DemoSpec(
        "table-custom-selection",
        "table",
        "自定义选择项",
        "通过 rowSelection.selections 提供全选、反选、清空以及奇数行和偶数行选择。",
        custom_selection,
    ),
    DemoSpec(
        "table-filter-sorter",
        "table",
        "筛选和排序",
        "列配置支持筛选菜单与命名排序函数。",
        filter_sorter,
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-tree-filter",
        "table",
        "树型筛选菜单",
        "使用 filterMode='tree' 展示层级筛选菜单。",
        tree_filter,
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-filter-search",
        "table",
        "自定义筛选的搜索",
        "通过 filterSearch 搜索树型姓名筛选项和住址筛选项。",
        filter_search,
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-multiple-sorter",
        "table",
        "多列排序",
        "使用 sorter.multiple 配置语文、数学和英语成绩的排序优先级，并通过回调执行排序。",
        multiple_sorter,
        python_callback=callback_source("sort_table_scores"),
    ),
    DemoSpec(
        "table-controlled-filter-sorter",
        "table",
        "可控的筛选和排序",
        "通过回调控制 filteredValue 和 sortOrder，可单独清除筛选或同时清除筛选与排序。",
        controlled_filter_sorter,
        python_callback=callback_source("control_table_filter_sorter"),
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-custom-filter-dropdown",
        "table",
        "自定义筛选菜单",
        "通过列的 searchable 配置提供搜索、重置和高亮。",
        custom_filter_dropdown,
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-remote-data",
        "table",
        "远程加载数据",
        "通过服务端回调处理分页、筛选和排序，并保留跨页选择。示例使用本地数据，可将 remote_page 替换为数据库或远程接口查询。",
        remote_data,
        python_callback=callback_source("load_remote_table"),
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
        "显示列边框、页头和页脚，并将现金资产列右对齐。",
        bordered,
    ),
    DemoSpec(
        "table-expand",
        "table",
        "可展开",
        "展开行显示详细说明，使用 rowExpandable 禁用指定行的展开，并同步 expandedRowKeys。",
        expandable,
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-expand-all",
        "table",
        "展开全部行",
        "表头按钮一键展开或收起当前页的可展开行，不影响其他页。",
        expand_all,
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-special-column-order",
        "table",
        "特殊列排序",
        "使用 type='expand' 和 type='selection' 控制展开列与选择列的显示顺序。",
        special_column_order,
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-merged-cells",
        "table",
        "表格行/列合并",
        "通过 colSpan、rowSpan 和 onCell 合并单元格。",
        merged_cells,
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-tree",
        "table",
        "树形数据展示",
        "使用 children 展示多层树形数据；关闭严格选择时父子选择联动，开启后各节点独立选择。",
        tree_data,
        python_callback=callback_source("update_tree_selection"),
    ),
    DemoSpec("table-fixed-header", "table", "固定表头", "指定纵向滚动高度后固定表头。", fixed_header, wide=True),
    DemoSpec(
        "table-auto-height",
        "table",
        "自动高度",
        "表格在固定高度容器内自动分配表头、滚动区域和分页空间，可切换多数据与少数据。",
        auto_height,
        python_callback=callback_source("update_auto_height_data"),
        python_preamble="from dash import Input, Output, ctx, no_update",
        wide=True,
    ),
    DemoSpec(
        "table-fixed-columns",
        "table",
        "固定列",
        "通过横向滚动和 fixed 固定首尾列。",
        fixed_columns,
        wide=True,
    ),
    DemoSpec(
        "table-stacked-fixed-columns",
        "table",
        "堆叠固定列",
        "横向滚动时混合展示左右固定列。",
        stacked_fixed_columns,
        wide=True,
    ),
    DemoSpec(
        "table-fixed-header-columns",
        "table",
        "固定头和列",
        "同时固定表头和首尾列。",
        fixed_header_columns,
        wide=True,
    ),
    DemoSpec(
        "table-hidden-columns",
        "table",
        "隐藏列",
        "通过 hidden 配置和回调切换八列的显示。",
        hidden_columns,
        python_callback=callback_source("update_hidden_columns"),
    ),
    DemoSpec(
        "table-grouping-columns",
        "table",
        "表头分组",
        "通过 columns.children 创建多级表头。",
        grouping_columns,
        javascript=TABLE_JS,
        wide=True,
    ),
    DemoSpec(
        "table-editable-cell",
        "table",
        "可编辑单元格",
        "点击姓名单元格编辑，按回车或移出焦点保存并校验必填项；通过回调新增和删除行。",
        editable_cells,
        python_callback=callback_source("update_editable_cells"),
    ),
    DemoSpec(
        "table-editable-row",
        "table",
        "可编辑行",
        "在行内编辑姓名、年龄和住址，校验后保存或取消；切换分页会退出编辑。",
        editable_rows,
        python_callback=callback_source("update_editable_row"),
    ),
    DemoSpec(
        "table-nested",
        "table",
        "嵌套子表格",
        "使用预先构造的子表格展示升级详情，并对比默认、中等和紧凑尺寸。",
        nested_table,
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-drag-sort",
        "table",
        "拖拽排序",
        "使用 DragDropProvider 和 Sortable，在浏览器端调整行顺序。",
        drag_sort_rows,
        python_callback=TABLE_DRAG_ROWS_CALLBACK,
        javascript=TABLE_DRAG_ROWS_JS,
        python_preamble="from dash import ClientsideFunction, Input, Output, State",
        wide=True,
    ),
    DemoSpec(
        "table-column-drag-sort",
        "table",
        "列拖拽排序",
        "在列标题中使用 Sortable，在浏览器端调整列顺序。",
        drag_sort_columns,
        wide=True,
    ),
    DemoSpec(
        "table-drag-handle",
        "table",
        "拖拽手柄列",
        "使用 Sortable.handle 作为拖拽手柄，在浏览器端调整行顺序。",
        drag_handle_rows,
        python_callback=TABLE_DRAG_HANDLE_CALLBACK,
        javascript=TABLE_DRAG_ROWS_JS,
        python_preamble="from dash import ClientsideFunction, Input, Output, State",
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
    ),
    DemoSpec(
        "table-custom-empty",
        "table",
        "自定义空状态",
        "切换有数据和空数据状态，通过 locale.emptyText 自定义提示和筛选空状态。",
        custom_empty,
        python_callback=callback_source("toggle_empty_data"),
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-summary",
        "table",
        "总结栏",
        "计算借款、还款和余额，并使用 TableSummary 演示普通总结栏和固定总结栏。",
        summary,
    ),
    DemoSpec(
        "table-virtual",
        "table",
        "虚拟列表",
        "展示一万行数据，可切换固定列、边框、展开、空数据和数据量，并滚动到指定行。",
        virtual_list,
        python_callback=callback_source("update_virtual_options", "scroll_virtual_table"),
        javascript=TABLE_JS,
        wide=True,
    ),
    DemoSpec("table-responsive", "table", "响应式", "通过列 responsive 配置控制不同断点下的可见列。", responsive),
    DemoSpec(
        "table-pagination",
        "table",
        "分页设置",
        "通过 Dash 回调配置顶部和底部分页位置。",
        pagination,
        python_callback=callback_source("update_table_pagination"),
    ),
    DemoSpec(
        "table-sticky",
        "table",
        "随页面滚动的固定表头和滚动条",
        "使用 sticky 固定表头和滚动条，通过开关切换总结栏固定在顶部或底部。",
        sticky,
        python_callback=callback_source("update_sticky_summary"),
        wide=True,
    ),
    DemoSpec(
        "table-dynamic-settings",
        "table",
        "动态控制表格属性",
        "动态切换边框、加载、标题、页脚、展开、选择、滚动、数据、省略、尺寸、布局和分页位置。",
        dynamic_settings,
        python_callback=callback_source("update_dynamic_table"),
        javascript=TABLE_JS,
    ),
    DemoSpec(
        "table-style-class",
        "table",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
    DemoSpec(
        "table-dash-state",
        "table",
        "Dash 状态回调",
        "同时观察分页、筛选、排序和行选择状态。",
        dash_state,
        python_callback=callback_source("show_table_state"),
        javascript=TABLE_JS,
        source="dash",
    ),
)


DEMOS = tuple(
    replace(demo, python_callback_dependencies=tuple(referenced_names(ast.parse(demo.python_callback)))) for demo in DEMOS
)
