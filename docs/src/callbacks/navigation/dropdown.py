"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import time

from dash import ALL, ClientsideFunction, Input, Output, State, ctx
from dash.exceptions import PreventUpdate

from ...utils.i18n import localize_component, normalize_locale


def register_selection_actions(app):
    app.clientside_callback(
        ClientsideFunction(namespace="dropdownSelection", function_name="applyAction"),
        Output("dropdown-selection-message", "content"),
        Output("dropdown-selection-message", "key"),
        Input("dropdown-selection-menu", "n_clicks"),
        State("dropdown-selection-menu", "activeKey"),
        State("dropdown-selection-menu", "menu"),
        prevent_initial_call=True,
    )


def register_button_messages(app):
    @app.callback(
        Output("dropdown-button-message", "content"),
        Output("dropdown-button-message", "key"),
        Input({"type": "dropdown-button-main", "index": ALL}, "n_clicks"),
        Input({"type": "dropdown-button-menu", "index": ALL}, "n_clicks"),
        State("dropdown-button-message-text", "data"),
        prevent_initial_call=True,
    )
    def show_button_message(_main_clicks, _menu_clicks, messages):
        trigger = ctx.triggered_id
        count = ctx.triggered[0]["value"]
        if not isinstance(trigger, dict) or not count:
            raise PreventUpdate
        return messages[trigger["type"]], f"{trigger['type']}-{trigger['index']}-{count}"


def register_callbacks(app):
    @app.callback(
        Output("dropdown-event-output", "children"),
        Input("dropdown-event-demo", "activeKey"),
        Input("dropdown-event-demo", "n_clicks"),
        State("locale", "data"),
    )
    def show_dropdown_click(active_key, count, locale):
        if not active_key:
            return localize_component("尚未点击", locale)
        return (
            f"Clicked menu item {active_key}, {count} times"
            if normalize_locale(locale) == "en-us"
            else f"点击菜单项 {active_key}，累计 {count} 次"
        )

    app.clientside_callback(
        """function (clicks, activeKey) {
            return clicks && activeKey === "3" ? false : window.dash_clientside.no_update;
        }""",
        Output("dropdown-controlled-demo", "open"),
        Input("dropdown-controlled-demo", "n_clicks"),
        State("dropdown-controlled-demo", "activeKey"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("dropdown-loading-primary-status", "children"),
        Input("dropdown-loading-primary", "n_clicks"),
        prevent_initial_call=True,
        running=[(Output("dropdown-loading-primary", "loading"), True, False)],
    )
    def load_primary(clicks):
        time.sleep(1.5)
        return clicks

    @app.callback(
        Output("dropdown-loading-default-status", "children"),
        Input("dropdown-loading-default", "n_clicks"),
        prevent_initial_call=True,
        running=[(Output("dropdown-loading-default", "loading"), True, False)],
    )
    def load_default(clicks):
        time.sleep(1.5)
        return clicks

    @app.callback(
        Output("dropdown-selectable-output", "children"),
        Input("dropdown-selectable-demo", "selectedKeys"),
        State("locale", "data"),
    )
    def show_dropdown_selection(selected_keys, locale):
        if not selected_keys:
            return localize_component("当前未选择", locale)
        prefix = "Selected: " if normalize_locale(locale) == "en-us" else "当前选择："
        return f"{prefix}{', '.join(selected_keys)}"

    register_selection_actions(app)
    register_button_messages(app)
