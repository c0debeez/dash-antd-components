"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import time

from dash import ClientsideFunction, Input, Output, State, ctx, no_update

from ...layouts.data_display.listy.layout import sortable_item

PAGE_SIZE = 50


def apply_listy_reorder(event, items):
    if not event or event["type"] != "dragEnd" or event["canceled"]:
        return no_update

    source = event.get("source") or {}
    target = event.get("target") or {}
    source_id = source.get("id")
    target_id = target.get("id")
    if target_id is None or source_id == target_id:
        return no_update

    item_ids = [item["id"] for item in items]
    source_index = next(
        (index for index, item_id in enumerate(item_ids) if item_id == source_id),
        None,
    )
    target_index = next(
        (index for index, item_id in enumerate(item_ids) if item_id == target_id),
        None,
    )
    if source_index is None or target_index is None:
        return no_update

    item_ids.insert(target_index, item_ids.pop(source_index))
    return [sortable_item(item_id, index) for index, item_id in enumerate(item_ids)]


def register_callbacks(app):
    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="populateVirtualListy"),
        Output("listy-virtual-demo", "items"),
        Input("listy-virtual-demo", "id"),
    )

    @app.callback(
        Output("listy-drag-sorting-list", "items"),
        Input("listy-drag-sorting-provider", "dragEvent"),
        State("listy-drag-sorting-list", "items"),
        prevent_initial_call=True,
    )
    def reorder_listy_items(event, items):
        return apply_listy_reorder(event, items)

    @app.callback(
        Output("listy-infinite-demo", "items"),
        Output("listy-infinite-status", "children"),
        Input("listy-infinite-demo", "scrollPosition"),
        State("listy-infinite-demo", "items"),
        prevent_initial_call=True,
        running=[
            (Output("listy-infinite-spinner", "hidden"), False, True),
            (Output("listy-infinite-status", "hidden"), True, False),
        ],
    )
    def load_more_items(position, items):
        if not position or position["scrollHeight"] - position["scrollTop"] - position["clientHeight"] > 200:
            return no_update, no_update
        time.sleep(0.6)
        offset = len(items or [])
        next_items = [
            *(items or []),
            *[{"id": offset + index, "children": f"Item {offset + index}"} for index in range(PAGE_SIZE)],
        ]
        return next_items, f"{len(next_items)} items loaded"

    @app.callback(
        Output("listy-scroll-demo", "scrollTo"),
        Input("listy-scroll-top", "n_clicks"),
        Input("listy-scroll-item", "n_clicks"),
        prevent_initial_call=True,
    )
    def scroll_listy(_top, _item):
        if ctx.triggered_id == "listy-scroll-item":
            return {"key": "item-150", "align": "top"}
        return 0
