"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json
from typing import cast

from dash import Input, Output, State, ctx
from dash.exceptions import PreventUpdate

import dash_antd_components as dac

from ...utils.i18n import localize_component, normalize_locale


def _edit_items(editAction, action, target_key, items, active_key, locale="zh-cn"):
    if action == "add":
        new_key = f"newTab{editAction}"
        return [
            *items,
            {
                "key": new_key,
                "label": localize_component("新标签页", locale),
                "children": localize_component("新标签页的内容", locale),
            },
        ], new_key

    if action != "remove" or not target_key:
        raise PreventUpdate

    target_index = next(index for index, item in enumerate(items) if item["key"] == target_key)
    new_items = [item for item in items if item["key"] != target_key]
    if target_key == active_key and new_items:
        active_key = new_items[min(target_index, len(new_items) - 1)]["key"]
    return new_items, active_key


def register_callbacks(app):  # noqa: C901
    @app.callback(Output("tabs-indicator-demo", "indicator"), Input("tabs-indicator-align", "value"))
    def update_indicator(align):
        return {
            "size": {
                "function": "tabs.indicatorSize",
                "options": {"subtract": 20},
            },
            "align": align,
        }

    @app.callback(Output("tabs-slide-demo", "tabPlacement"), Input("tabs-slide-placement", "value"))
    def update_slide_placement(value):
        return value

    @app.callback(
        Output("tabs-extra-demo", "tabBarExtraContent"),
        Input("tabs-extra-position", "value"),
        State("usage-preferences", "data"),
    )
    def update_extra_content(positions, preferences):
        locale = normalize_locale(preferences)
        content = {}
        if "left" in (positions or []):
            content["left"] = dac.Button(
                cast(str, localize_component("左侧附加操作", locale)),
                style={"marginInlineEnd": 16},
            )
        if "right" in (positions or []):
            content["right"] = dac.Button(
                cast(str, localize_component("右侧附加操作", locale)),
                style={"marginInlineStart": 16},
            )
        return content or None

    @app.callback(
        Output("tabs-size-line", "size"),
        Output("tabs-size-card", "size"),
        Output("tabs-size-editable", "size"),
        Input("tabs-size-value", "value"),
    )
    def update_sizes(value):
        return value, value, value

    @app.callback(
        Output("tabs-size-editable", "items"),
        Output("tabs-size-editable", "activeKey"),
        prevent_initial_call=True,
        inputs={
            "editAction": Input("tabs-size-editable", "editAction"),
            "action": State("tabs-size-editable", "editAction"),
            "target_key": State("tabs-size-editable", "editedKey"),
            "items": State("tabs-size-editable", "items"),
            "active_key": State("tabs-size-editable", "activeKey"),
            "preferences": State("usage-preferences", "data"),
        },
    )
    def edit_size_tabs(editAction, action, target_key, items, active_key, preferences):
        return _edit_items(
            editAction,
            action,
            target_key,
            items,
            active_key,
            normalize_locale(preferences),
        )

    @app.callback(Output("tabs-placement-demo", "tabPlacement"), Input("tabs-placement-value", "value"))
    def update_placement(value):
        return value

    @app.callback(
        Output("tabs-editable-demo", "items"),
        Output("tabs-editable-demo", "activeKey"),
        prevent_initial_call=True,
        inputs={
            "editAction": Input("tabs-editable-demo", "editAction"),
            "action": State("tabs-editable-demo", "editAction"),
            "target_key": State("tabs-editable-demo", "editedKey"),
            "items": State("tabs-editable-demo", "items"),
            "active_key": State("tabs-editable-demo", "activeKey"),
            "preferences": State("usage-preferences", "data"),
        },
    )
    def edit_tabs(editAction, action, target_key, items, active_key, preferences):
        return _edit_items(
            editAction,
            action,
            target_key,
            items,
            active_key,
            normalize_locale(preferences),
        )

    @app.callback(
        Output("tabs-custom-add-demo", "items"),
        Output("tabs-custom-add-demo", "activeKey"),
        prevent_initial_call=True,
        inputs={
            "add_clicks": Input("tabs-custom-add-button", "n_clicks"),
            "editAction": Input("tabs-custom-add-demo", "editAction"),
            "action": State("tabs-custom-add-demo", "editAction"),
            "target_key": State("tabs-custom-add-demo", "editedKey"),
            "items": State("tabs-custom-add-demo", "items"),
            "active_key": State("tabs-custom-add-demo", "activeKey"),
            "preferences": State("usage-preferences", "data"),
        },
    )
    def edit_custom_tabs(add_clicks, editAction, action, target_key, items, active_key, preferences):
        locale = normalize_locale(preferences)
        if ctx.triggered_id == "tabs-custom-add-button":
            return _edit_items(add_clicks, "add", None, items, active_key, locale)
        return _edit_items(editAction, action, target_key, items, active_key, locale)

    @app.callback(
        Output("tabs-draggable-demo", "items"),
        Output("tabs-draggable-demo", "renderTabBar"),
        Input("tabs-draggable-provider", "dragEvent"),
        State("tabs-draggable-demo", "items"),
        prevent_initial_call=True,
    )
    def reorder_tabs(event, items):
        if not event or event["type"] != "dragEnd" or event["canceled"]:
            raise PreventUpdate

        source = event.get("source") or {}
        source_key = (source.get("data") or {}).get("key", source.get("id"))
        target_index = source.get("index")
        reordered = [{**item} for item in items]
        source_index = next(
            (index for index, item in enumerate(reordered) if str(item.get("key")) == str(source_key)),
            None,
        )
        if source_index is None or not isinstance(target_index, int) or source_index == target_index:
            raise PreventUpdate
        moved_item = reordered.pop(source_index)
        reordered.insert(target_index, moved_item)
        return reordered, {
            "function": "tabs.draggableTabBar",
            "options": {
                "idPrefix": "tabs-draggable-",
                "group": "tabs-draggable",
                "keys": [item["key"] for item in reordered],
            },
        }

    @app.callback(
        Output("tabs-state-output", "code"),
        Input("tabs-state-demo", "activeKey"),
        Input("tabs-state-demo", "clickedKey"),
        Input("tabs-state-demo", "n_clicks"),
    )
    def show_tabs_state(active_key, clicked_key, clicks):
        return json.dumps(
            {
                "activeKey": active_key,
                "clickedKey": clicked_key,
                "n_clicks": clicks or 0,
            },
            ensure_ascii=False,
            indent=2,
        )
