"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from typing import Any, TypedDict

from dash import Input, Output, State, ctx, html
from dash.exceptions import PreventUpdate

import dash_antd_components as dac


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


def bordered():
    return dac.Table(
        bordered=True,
        title=html.Strong("用户信息"),
        footer={"function": "table.footer"},
        columns=BASIC_COLUMNS,
        dataSource=DATA[:3],
        pagination=False,
    )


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
