"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import time

from dash import Input, Output, State

from ...utils.i18n import localize_component, normalize_locale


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

    @app.callback(
        Output("dropdown-controlled-demo", "open"),
        inputs={
            "open_": Input("dropdown-controlled-demo", "open"),
            "active_key": Input("dropdown-controlled-demo", "activeKey"),
            "source": Input("dropdown-controlled-demo", "openChangeSource"),
        },
    )
    def control_dropdown_open(open_, active_key, source):
        if source == "menu":
            return active_key != "3"
        return open_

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
