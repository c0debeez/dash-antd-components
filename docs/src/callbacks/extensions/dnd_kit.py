"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json

from dash import ClientsideFunction, Input, Output, State
from dash.exceptions import PreventUpdate

import dash_antd_components as dac

from ...utils.i18n import localize_component, normalize_locale

ITEM_STYLE = {
    "padding": "12px 16px",
    "border": "1px solid var(--ant-color-border)",
    "borderRadius": 6,
    "background": "var(--ant-color-bg-container)",
    "boxShadow": "var(--ant-box-shadow-tertiary)",
}


def show_typed_drop(event):
    if not event or event["type"] != "dragEnd":
        raise PreventUpdate
    return json.dumps(
        {
            "source": (event.get("source") or {}).get("id"),
            "target": (event.get("target") or {}).get("id"),
        },
        ensure_ascii=False,
        indent=2,
    )


def register_callbacks(app):
    @app.callback(
        Output("dnd-basic-source", "children"),
        Output("dnd-basic-target-content", "children"),
        Input("dnd-basic-provider", "dragEvent"),
        State("preferences", "data"),
        prevent_initial_call=True,
    )
    def move_to_droppable(event, preferences):
        if not event or event["type"] != "dragEnd" or event["canceled"]:
            raise PreventUpdate

        locale = normalize_locale(preferences)
        draggable_label = localize_component("拖动我", locale)
        drop_label = localize_component("放到这里", locale)
        draggable = dac.Draggable(
            draggable_label,
            id="dnd-basic-card",
            dragId="basic-card",
            data={"label": draggable_label},
            type="card",
            style={**ITEM_STYLE, "width": 120, "textAlign": "center"},
        )
        if (event.get("target") or {}).get("id") == "basic-target":
            return None, draggable
        return draggable, drop_label

    app.callback(
        Output("dnd-typed-event", "code"),
        Input("dnd-typed-provider", "dragEvent"),
        prevent_initial_call=True,
    )(show_typed_drop)

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="reorderSortableChildren"),
        Output("dnd-sortable-list", "children"),
        Output("dnd-sortable-event", "code"),
        Output("dnd-sortable-order", "data"),
        Input("dnd-sortable-provider", "dragEvent"),
        State("dnd-sortable-list", "children"),
        State("dnd-sortable-order", "data"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("dnd-sortable-save-response", "data"),
        Input("dnd-sortable-order", "data"),
        prevent_initial_call=True,
    )
    def save_sortable_order(order):
        """Validate the final order; a real app can persist it here."""
        if not order or len(order.get("ids", [])) != 5 or set(order["ids"]) != {f"sortable-{item}" for item in range(1, 6)}:
            raise PreventUpdate
        return {"revision": order["revision"], "ids": order["ids"]}
