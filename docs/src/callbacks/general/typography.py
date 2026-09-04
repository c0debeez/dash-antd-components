"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json
import uuid
from typing import Any, cast

from dash import ALL, MATCH, Input, Output, State, ctx, no_update

import dash_antd_components as dac


def register_callbacks(app):  # noqa: C901
    @app.callback(
        Output({"type": "typography-editable-item", "index": MATCH}, "children"),
        Output({"type": "typography-editable-item", "index": MATCH}, "ellipsis"),
        Input({"type": "typography-editable-item", "index": MATCH}, "editableText"),
        State({"type": "typography-editable-item", "index": MATCH}, "id"),
        prevent_initial_call=True,
    )
    def sync_editable_text(value, component_id):
        if component_id["index"] == "suffix":
            value = value or ""
            return value[:-12], {"suffix": value[-12:]}
        return value, no_update

    @app.callback(
        Output({"type": "typography-editable-item", "index": "trigger"}, "editable"),
        Input("typography-editable-trigger-control", "value"),
    )
    def set_edit_trigger(value):
        trigger_types = {
            "icon": ["icon"],
            "text": ["text"],
            "both": ["icon", "text"],
        }
        return {
            "tooltip": "click to edit text",
            "triggerType": trigger_types.get(value, ["icon"]),
        }

    @app.callback(
        Output("typography-editable-output", "children"),
        Input({"type": "typography-editable-item", "index": ALL}, "editing"),
        State({"type": "typography-editable-item", "index": ALL}, "id"),
        prevent_initial_call=True,
    )
    def show_edit_state(editing_values, component_ids):
        ids = cast(list[dict[str, Any]], component_ids)
        component_id = cast(dict[str, Any], ctx.triggered_id)
        component_index = ids.index(component_id)
        editing = bool(editing_values[component_index])
        return json.dumps(
            {"action": "start" if editing else "end", "editing": editing},
            ensure_ascii=False,
        )

    @app.callback(
        Output("typography-editable-text-output", "children"),
        Input({"type": "typography-editable-item", "index": ALL}, "editableText"),
        State({"type": "typography-editable-item", "index": ALL}, "id"),
        prevent_initial_call=True,
    )
    def show_editable_text(editable_values, component_ids):
        ids = cast(list[dict[str, Any]], component_ids)
        component_id = cast(dict[str, Any], ctx.triggered_id)
        component_index = ids.index(component_id)
        return json.dumps(
            {"editableText": editable_values[component_index]},
            ensure_ascii=False,
        )

    @app.callback(
        Output("typography-copyable-output", "children"),
        Input("typography-copyable-basic", "n_copy"),
        prevent_initial_call=True,
    )
    def show_copy_event(n_copy):
        if n_copy:
            return dac.Message(f"Copied {n_copy} time{'s' if n_copy > 1 else ''}!", type="success", key=str(uuid.uuid4()))
        return no_update

    app.clientside_callback(
        """function (enabled) {
            const textEllipsis = {tooltip: {title: "I am ellipsis now!", placement: "top"}};
            return enabled
                ? [
                    true,
                    {rows: 2, expandable: true, symbol: "more"},
                    textEllipsis,
                    {width: 200},
                    textEllipsis,
                    {width: 200}
                ]
                : [false, false, false, null, false, null];
        }""",
        Output("typography-ellipsis-basic", "ellipsis"),
        Output("typography-ellipsis-expandable", "ellipsis"),
        Output("typography-ellipsis-text", "ellipsis"),
        Output("typography-ellipsis-text", "style"),
        Output("typography-ellipsis-code", "ellipsis"),
        Output("typography-ellipsis-code", "style"),
        Input("typography-ellipsis-switch", "checked"),
    )

    @app.callback(
        Output("typography-ellipsis-output", "children"),
        Input("typography-ellipsis-basic", "ellipsisVisible"),
        Input("typography-ellipsis-expandable", "ellipsisExpanded"),
        prevent_initial_call=True,
    )
    def show_ellipsis_state(visible, expanded):
        return json.dumps(
            {
                "ellipsisVisible": bool(visible),
                "ellipsisExpanded": bool(expanded),
            },
            ensure_ascii=False,
        )

    @app.callback(
        Output("typography-controlled-paragraph", "ellipsis"),
        Output("typography-controlled-paragraph", "ellipsisExpanded"),
        Output("typography-controlled-switch", "checked"),
        Input("typography-controlled-switch", "checked"),
        Input("typography-controlled-rows", "value"),
        Input("typography-controlled-paragraph", "ellipsisExpanded"),
    )
    def control_ellipsis(checked, rows, expanded):
        if ctx.triggered_id == "typography-controlled-paragraph":
            checked = bool(expanded)
        expanded = bool(checked)
        return (
            {
                "rows": rows,
                "expandable": "collapsible",
                "expanded": expanded,
            },
            expanded,
            expanded,
        )

    app.clientside_callback(
        """function (rows) {
            return {rows: rows, expandable: true, suffix: "--William Shakespeare"};
        }""",
        Output("typography-suffix-paragraph", "ellipsis"),
        Input("typography-suffix-rows", "value"),
    )
