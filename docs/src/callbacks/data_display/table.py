"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import ALL, Input, Output, State, ctx, no_update
from dash.exceptions import PreventUpdate

from ...layouts.data_display.table.layout import (
    HIDDEN_COLUMNS,
    auto_height_rows,
    cell_edit_rows,
    controlled_columns,
    dynamic_columns,
    dynamic_rows,
    empty_columns,
    generated_rows,
    remote_page,
    row_edit_rows,
    selection_config,
    sorted_score_rows,
    sticky_summary,
    virtual_columns,
    virtual_rows,
)
from ...utils.i18n import localize_component, normalize_locale


def localized(value, preferences):
    return localize_component(value, normalize_locale(preferences))


def reorder_from_drag_event(event, items):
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


def update_row_sortable_indices(rows):
    for index, row in enumerate(rows):
        for value in row.values():
            if isinstance(value, dict) and value.get("type") == "Sortable":
                value["props"]["index"] = index
    return rows


def register_callbacks(app):  # noqa: C901
    @app.callback(
        Output("table-auto-height-control", "dataSource"),
        Output("table-auto-height-control", "pagination"),
        Input("table-auto-height-more", "checked"),
        Input("table-auto-height-control", "paginationInfo"),
        State("preferences", "data"),
    )
    def update_auto_height_data(has_more, pagination_info, preferences):
        if ctx.triggered_id == "table-auto-height-control":
            return no_update, {
                "current": pagination_info["current"],
                "pageSize": pagination_info["pageSize"],
            }
        rows = auto_height_rows(30 if has_more else 2)
        return localized(rows, preferences), {"current": 1, "pageSize": 10}

    @app.callback(Output("table-selection", "rowSelection"), Input("table-selection-type", "value"))
    def update_table_selection_type(selection_type):
        return selection_config(selection_type)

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
        Output("table-selection-reload", "disabled"),
        Input("table-selection-action", "selectedRowKeys"),
        State("preferences", "data"),
    )
    def show_table_selection_action(selected_keys, preferences):
        selected_keys = selected_keys or []
        return localized(f"已选择 {len(selected_keys)} 项", preferences), not bool(selected_keys)

    @app.callback(
        Output("table-selection-action", "selectedRowKeys"),
        Input("table-selection-reload", "n_clicks"),
        prevent_initial_call=True,
        running=[(Output("table-selection-reload", "loading"), True, False)],
    )
    def clear_table_selection(_):
        import time

        time.sleep(1)
        return []

    @app.callback(
        Output("table-controlled", "columns"),
        Input("table-controlled-sort", "n_clicks"),
        Input("table-controlled-filter", "n_clicks"),
        Input("table-controlled-clear", "n_clicks"),
        Input("table-controlled", "filters"),
        Input("table-controlled", "sorter"),
        State("table-controlled", "columns"),
        State("preferences", "data"),
    )
    def control_table_filter_sorter(_, __, ___, filters, sorter, columns, preferences):
        trigger = ctx.triggered_id
        if trigger in ("table-controlled-sort", "table-controlled-filter", "table-controlled-clear"):
            filters = {column["key"]: column.get("filteredValue") for column in columns}
            sorter = next(
                ({"columnKey": column["key"], "order": column["sortOrder"]} for column in columns if column.get("sortOrder")), {}
            )
        if trigger == "table-controlled-sort":
            sorter = {"columnKey": "age", "order": "descend"}
        elif trigger == "table-controlled-filter":
            filters = {}
        elif trigger == "table-controlled-clear":
            filters, sorter = {}, {}
        return localized(controlled_columns(filters, sorter), preferences)

    @app.callback(Output("table-multiple-sorter", "dataSource"), Input("table-multiple-sorter", "sorter"))
    def sort_table_scores(sorter):
        return sorted_score_rows(sorter)

    @app.callback(
        Output("table-remote", "dataSource"),
        Output("table-remote", "pagination"),
        Input("table-remote", "paginationInfo"),
        Input("table-remote", "filters"),
        Input("table-remote", "sorter"),
        Input("table-remote-reload", "n_clicks"),
        State("preferences", "data"),
        running=[(Output("table-remote", "loading"), True, False)],
    )
    def load_remote_table(pagination, filters, sorter, _, preferences):
        rows, page = remote_page(pagination, filters, sorter)
        return localized(rows, preferences), page

    @app.callback(
        Output("table-tree-data", "rowSelection"),
        Input("table-tree-check-strictly", "checked"),
    )
    def update_tree_selection(check_strictly):
        return {"type": "checkbox", "checkStrictly": check_strictly}

    @app.callback(Output("table-hidden", "columns"), Input("table-hidden-control", "value"), State("preferences", "data"))
    def update_hidden_columns(visible_keys, preferences):
        visible = set(visible_keys or [])
        return localized([{**column, "hidden": column["key"] not in visible} for column in HIDDEN_COLUMNS], preferences)

    @app.callback(
        Output("table-editable-cell", "dataSource"),
        Output("table-cell-next-key", "data"),
        Input("table-cell-add", "n_clicks"),
        Input({"type": "table-cell-delete", "key": ALL}, "n_confirm"),
        State("table-editable-cell", "dataSource"),
        State("table-cell-next-key", "data"),
        State("preferences", "data"),
        prevent_initial_call=True,
    )
    def update_editable_cells(add_clicks, confirmations, rows, next_key, preferences):
        trigger = ctx.triggered_id
        if trigger == "table-cell-add" and not add_clicks:
            raise PreventUpdate
        if isinstance(trigger, dict) and not any(confirmations or []):
            raise PreventUpdate
        records = [{field: row[field] for field in ("key", "name", "age", "address")} for row in rows]
        if trigger == "table-cell-add":
            records.append(generated_rows(next_key + 1)[next_key])
            next_key += 1
        elif isinstance(trigger, dict):
            records = [row for row in records if str(row["key"]) != trigger["key"]]
        else:
            raise PreventUpdate
        rendered = cell_edit_rows(records)
        for row in rendered:
            row["operation"] = localized(row["operation"], preferences)
        return rendered, next_key

    @app.callback(
        Output("table-editable-row", "dataSource"),
        Output("table-row-records", "data"),
        Output("table-row-editing", "data"),
        Output("table-row-error", "children"),
        Input({"type": "table-row-edit", "key": ALL}, "n_clicks"),
        Input({"type": "table-row-save", "key": ALL}, "n_clicks"),
        Input({"type": "table-row-cancel", "key": ALL}, "n_confirm"),
        Input("table-editable-row", "paginationInfo"),
        State({"type": "table-row-input", "field": ALL, "key": ALL}, "value"),
        State({"type": "table-row-input", "field": ALL, "key": ALL}, "id"),
        State("table-row-records", "data"),
        State("table-row-editing", "data"),
        State("preferences", "data"),
        prevent_initial_call=True,
    )
    def update_editable_row(edit_clicks, save_clicks, confirmations, pagination, values, ids, records, editing_key, preferences):
        trigger = ctx.triggered_id
        if isinstance(trigger, dict):
            counts = {
                "table-row-edit": edit_clicks,
                "table-row-save": save_clicks,
                "table-row-cancel": confirmations,
            }[trigger["type"]]
            if not any(counts or []):
                raise PreventUpdate
            if trigger["type"] == "table-row-edit":
                editing_key = trigger["key"]
            elif trigger["type"] == "table-row-save":
                updated = {item["field"]: value for item, value in zip(ids, values, strict=True)}
                if (
                    not str(updated.get("name") or "").strip()
                    or not str(updated.get("address") or "").strip()
                    or updated.get("age") is None
                ):
                    return no_update, no_update, no_update, localized("请填写姓名、年龄和住址。", preferences)
                records = [{**row, **updated} if str(row["key"]) == editing_key else row for row in records]
                editing_key = None
            else:
                editing_key = None
        elif trigger == "table-editable-row":
            editing_key = None
        else:
            raise PreventUpdate
        rendered = row_edit_rows(records, editing_key)
        for row in rendered:
            row["operation"] = localized(row["operation"], preferences)
        return rendered, records, editing_key, ""

    @app.callback(
        Output("table-drag-rows", "dataSource"),
        Input("table-drag-rows-provider", "dragEvent"),
        State("table-drag-rows", "dataSource"),
        prevent_initial_call=True,
    )
    def reorder_table_rows(event, rows):
        return update_row_sortable_indices(reorder_from_drag_event(event, rows))

    @app.callback(
        Output("table-drag-columns", "columns"),
        Input("table-drag-columns-provider", "dragEvent"),
        State("table-drag-columns", "columns"),
        prevent_initial_call=True,
    )
    def reorder_table_columns(event, columns):
        reordered = [dict(column) for column in reorder_from_drag_event(event, columns)]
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
        return update_row_sortable_indices(reorder_from_drag_event(event, rows))

    @app.callback(
        Output("table-pagination-demo", "pagination"),
        Input("table-pagination-top", "value"),
        Input("table-pagination-bottom", "value"),
    )
    def update_table_pagination(top, bottom):
        return {"placement": [top, bottom]}

    @app.callback(
        Output("table-empty", "dataSource"),
        Output("table-empty", "columns"),
        Input("table-empty-toggle", "n_clicks"),
        State("preferences", "data"),
    )
    def toggle_empty_data(clicks, preferences):
        has_data = not bool((clicks or 0) % 2)
        return (
            localized(generated_rows(5, increasing_age=True) if has_data else [], preferences),
            localized(empty_columns(has_data), preferences),
        )

    @app.callback(
        Output("table-sticky", "summary"),
        Input("table-sticky-top", "checked"),
        State("preferences", "data"),
    )
    def update_sticky_summary(fixed_top, preferences):
        return localized(sticky_summary(fixed_top), preferences)

    @app.callback(
        Output("table-virtual", "dataSource"),
        Output("table-virtual-scroll", "disabled"),
        Input("table-virtual-count", "value"),
        Input("table-virtual-empty", "checked"),
        State("preferences", "data"),
        prevent_initial_call=True,
    )
    def update_virtual_data(count, empty, preferences):
        return localized(virtual_rows(0 if empty else count), preferences), empty or count < 1000

    @app.callback(
        Output("table-virtual", "columns"),
        Output("table-virtual", "bordered"),
        Output("table-virtual", "rowSelection"),
        Output("table-virtual", "expandable"),
        Output("table-virtual", "expandedRowKeys"),
        Input("table-virtual-fixed", "checked"),
        Input("table-virtual-bordered", "checked"),
        Input("table-virtual-expanded", "checked"),
        State("preferences", "data"),
        prevent_initial_call=True,
    )
    def update_virtual_options(fixed, bordered, expanded, preferences):
        return (
            localized(virtual_columns(fixed, expanded), preferences),
            bordered,
            None if expanded else {"type": "radio", "columnWidth": 48},
            {
                "columnWidth": 48,
                "expandedRowRender": {"function": "table.expandedRow"},
                "rowExpandable": {"function": "table.rowExpandable"},
            }
            if expanded
            else None,
            [],
        )

    @app.callback(
        Output("table-virtual", "scrollTo"),
        Input("table-virtual-scroll", "n_clicks"),
        prevent_initial_call=True,
    )
    def scroll_virtual_table(_):
        return {"index": 999}

    @app.callback(
        Output("table-dynamic", "bordered"),
        Output("table-dynamic", "loading"),
        Output("table-dynamic", "showHeader"),
        Output("table-dynamic", "rowSelection"),
        Output("table-dynamic", "scroll"),
        Output("table-dynamic", "dataSource"),
        Output("table-dynamic", "size"),
        Output("table-dynamic", "columns"),
        Output("table-dynamic", "expandable"),
        Output("table-dynamic", "title"),
        Output("table-dynamic", "footer"),
        Output("table-dynamic", "tableLayout"),
        Output("table-dynamic", "pagination"),
        Input("table-dynamic-bordered", "checked"),
        Input("table-dynamic-loading", "checked"),
        Input("table-dynamic-header", "checked"),
        Input("table-dynamic-selection", "checked"),
        Input("table-dynamic-scroll", "checked"),
        Input("table-dynamic-data", "checked"),
        Input("table-dynamic-size", "value"),
        Input("table-dynamic-ellipsis", "checked"),
        Input("table-dynamic-expandable", "checked"),
        Input("table-dynamic-title", "checked"),
        Input("table-dynamic-footer", "checked"),
        Input("table-dynamic-layout", "value"),
        Input("table-dynamic-x-scroll", "value"),
        Input("table-dynamic-top", "value"),
        Input("table-dynamic-bottom", "value"),
        State("preferences", "data"),
    )
    def update_dynamic_table(
        bordered,
        loading,
        show_header,
        selection,
        y_scroll,
        has_data,
        size,
        ellipsis,
        expandable,
        title,
        footer,
        layout,
        x_scroll,
        top,
        bottom,
        preferences,
    ):
        scroll = {}
        if y_scroll:
            scroll["y"] = 240
        if x_scroll != "unset":
            scroll["x"] = "120vw"
        return (
            bordered,
            loading,
            show_header,
            {"type": "checkbox"} if selection else None,
            scroll,
            localized(dynamic_rows() if has_data else [], preferences),
            size,
            localized(dynamic_columns(ellipsis, x_scroll), preferences),
            {"expandedRowRender": {"function": "table.expandedRow"}} if expandable else None,
            localized("这里是标题", preferences) if title else None,
            localized("这里是页脚", preferences) if footer else None,
            None if layout == "unset" else layout,
            {"placement": [top, bottom]},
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
