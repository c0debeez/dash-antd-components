"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json

from dash import Input, Output, State, no_update
from dash.exceptions import PreventUpdate

import dash_antd_components as dac

ITEM_STYLE = {
    "padding": "12px 16px",
    "border": "1px solid var(--ant-color-border)",
    "borderRadius": 6,
    "background": "var(--ant-color-bg-container)",
    "boxShadow": "var(--ant-box-shadow-tertiary)",
}


def register_callbacks(app):
    @app.callback(
        Output("dnd-basic-source", "children"),
        Output("dnd-basic-target-content", "children"),
        Input("dnd-basic-provider", "dragEvent"),
        prevent_initial_call=True,
    )
    def move_to_droppable(event):
        if not event or event["type"] != "dragEnd" or event["canceled"]:
            raise PreventUpdate

        draggable = dac.Draggable(
            "拖动我",
            id="dnd-basic-card",
            dragId="basic-card",
            data={"label": "拖动我"},
            type="card",
            style={**ITEM_STYLE, "width": 120, "textAlign": "center"},
        )
        if (event.get("target") or {}).get("id") == "basic-target":
            return None, draggable
        return draggable, "放到这里"

    @app.callback(
        Output("dnd-sortable-list", "children"),
        Output("dnd-sortable-event", "code"),
        Input("dnd-sortable-provider", "dragEvent"),
        State("dnd-sortable-list", "children"),
        prevent_initial_call=True,
    )
    def move_sortable_item(event, children):
        if not event:
            raise PreventUpdate

        event_output = json.dumps(event, ensure_ascii=False, indent=2)
        if event["type"] != "dragEnd" or event["canceled"]:
            return no_update, event_output

        source = event.get("source") or {}
        source_id = source.get("id")
        target_index = source.get("index")
        items = [{**item, "props": {**item["props"]}} for item in children]
        source_index = next(
            (index for index, item in enumerate(items) if str(item["props"].get("sortableId")) == str(source_id)),
            None,
        )
        if source_index is None or not isinstance(target_index, int) or source_index == target_index:
            return no_update, event_output
        moved_item = items.pop(source_index)
        items.insert(target_index, moved_item)
        for index, item in enumerate(items):
            item["props"]["index"] = index
        return items, event_output
