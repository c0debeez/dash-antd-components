"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import ALL, Input, Output, State, ctx, no_update

import dash_antd_components as dac

from ...utils.i18n import localize_component, normalize_locale

COLUMNS = 4

GUTTER = 16

MAX_ITEMS = 25

LIMIT_MESSAGE = "已超过最大数量限制，最多只能添加 25 个项目。"


def dynamic_card(key: int, height: int):
    return dac.Card(
        [
            str(key + 1),
            dac.Button(
                id={"type": "masonry-remove-item", "index": key},
                size="small",
                type="text",
                icon=dac.Icon(icon="close-outlined"),
                style={
                    "position": "absolute",
                    "insetBlockStart": 8,
                    "insetInlineEnd": 8,
                },
            ),
        ],
        size="small",
        style={"height": height, "position": "relative"},
    )


def render_dynamic_items(item_data):
    return [
        {
            **item,
            "data": item["height"],
            "children": dynamic_card(item["key"], item["height"]),
        }
        for item in item_data or []
    ]


def next_masonry_column(items, columns=COLUMNS, gutter=GUTTER):
    column_heights: list[float] = [0.0] * columns
    for item in items:
        column = item.get("column")
        if not isinstance(column, int) or not 0 <= column < columns:
            column = min(range(columns), key=column_heights.__getitem__)
        height = item.get("height", item.get("data", 0))
        if not isinstance(height, (int, float)):
            height = 0
        column_heights[column] += height + (gutter if column_heights[column] else 0)
    return min(range(columns), key=column_heights.__getitem__)


def persist_masonry_columns(items, layout_items):
    columns = {item["key"]: item["column"] for item in layout_items or []}
    changed = False
    updated_items = []
    for item in items or []:
        column = columns.get(item.get("key"))
        if column is None or item.get("column") == column:
            updated_items.append(item)
            continue
        updated_items.append({**item, "column": column})
        changed = True
    return updated_items, changed


def add_dynamic_item(item_data):
    if len(item_data) >= MAX_ITEMS:
        return item_data, False

    key = max((item["key"] for item in item_data), default=-1) + 1
    height = 50 + (key * 37) % 100
    column = next_masonry_column(item_data)
    return [
        *item_data,
        {
            "key": key,
            "column": column,
            "height": height,
        },
    ], True


def register_callbacks(app):
    @app.callback(
        Output("masonry-dynamic-store", "data"),
        Output("masonry-dynamic-message", "children"),
        Input("masonry-add-item", "n_clicks"),
        Input({"type": "masonry-remove-item", "index": ALL}, "n_clicks"),
        Input("masonry-dynamic", "layoutData"),
        State("masonry-dynamic-store", "data"),
        State("usage-preferences", "data"),
        prevent_initial_call=True,
    )
    def update_masonry_items(add_clicks, remove_clicks, layout_items, item_data, preferences):
        item_data = item_data or []

        if ctx.triggered_id == "masonry-dynamic":
            updated_items, changed = persist_masonry_columns(item_data, layout_items)
            return (updated_items if changed else no_update), no_update

        if ctx.triggered_id == "masonry-add-item":
            updated_items, added = add_dynamic_item(item_data)
            if not added:
                return no_update, dac.Message(
                    localize_component(LIMIT_MESSAGE, normalize_locale(preferences)),
                    type="warning",
                    key=f"masonry-limit-{add_clicks}",
                )
            return updated_items, no_update

        triggered_id = ctx.triggered_id
        if isinstance(triggered_id, dict) and triggered_id.get("type") == "masonry-remove-item":
            remove_key = triggered_id["index"]
            return [item for item in item_data if item["key"] != remove_key], no_update

        return no_update, no_update

    @app.callback(
        Output("masonry-dynamic", "items"),
        Input("masonry-dynamic-store", "data"),
    )
    def render_masonry_items(item_data):
        return render_dynamic_items(item_data)
