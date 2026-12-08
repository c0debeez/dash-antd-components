"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import time

from dash import ClientsideFunction, Input, Output, State, ctx, no_update

PAGE_SIZE = 50


def register_callbacks(app):
    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="populateVirtualListy"),
        Output("listy-virtual-demo", "items"),
        Input("listy-virtual-demo", "id"),
    )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="reorderListyItems"),
        Output("listy-drag-sorting-list", "items"),
        Input("listy-drag-sorting-provider", "dragEvent"),
        State("listy-drag-sorting-list", "items"),
        prevent_initial_call=True,
    )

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
        Input("listy-scroll-group", "n_clicks"),
        State("listy-scroll-group-select", "value"),
        State("listy-scroll-align", "value"),
        prevent_initial_call=True,
    )
    def scroll_listy(_top, _item, _group, group, align):
        if ctx.triggered_id == "listy-scroll-item":
            return {"key": "item-150", "align": align}
        if ctx.triggered_id == "listy-scroll-group":
            return {"groupKey": group, "align": align}
        return 0

    app.clientside_callback(
        'position => "scrollTop: " + Math.round(position?.scrollTop ?? 0) + " px"',
        Output("listy-scroll-position", "children"),
        Input("listy-scroll-demo", "scrollPosition"),
    )
