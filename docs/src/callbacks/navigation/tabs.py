"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json
from typing import cast

from dash import ClientsideFunction, Input, Output, State

import dash_antd_components as dac

from ...utils.i18n import localize_component, normalize_locale


def register_tab_edits(app, tabs_id, add_button_id=None):
    inputs = [Input(tabs_id, "n_edit")]
    if add_button_id:
        inputs.append(Input(add_button_id, "n_clicks"))
    app.clientside_callback(
        ClientsideFunction(
            namespace="navigationParityTabs",
            function_name="editWithButton" if add_button_id else "edit",
        ),
        Output(tabs_id, "items"),
        Output(tabs_id, "activeKey"),
        *inputs,
        State(tabs_id, "editAction"),
        State(tabs_id, "editedKey"),
        State(tabs_id, "items"),
        State(tabs_id, "activeKey"),
        State(f"{tabs_id}-new-labels", "data"),
        prevent_initial_call=True,
    )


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
        State("preferences", "data"),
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

    @app.callback(Output("tabs-placement-demo", "tabPlacement"), Input("tabs-placement-value", "value"))
    def update_placement(value):
        return value

    register_tab_edits(app, "tabs-size-editable")
    register_tab_edits(app, "tabs-editable-demo")
    register_tab_edits(app, "tabs-custom-add-demo", "tabs-custom-add-button")

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="reorderTabs"),
        Output("tabs-draggable-demo", "items"),
        Output("tabs-draggable-demo", "renderTabBar"),
        Input("tabs-draggable-provider", "dragEvent"),
        State("tabs-draggable-demo", "items"),
        prevent_initial_call=True,
    )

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
