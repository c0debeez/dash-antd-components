"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

import dash_antd_components as dac
from dash_antd_components.Icon import IconName

from ...utils.i18n import localize_component, normalize_locale


def menu_icon(name: IconName):
    return dac.Icon(icon=name)


SUBMENU_THEME_ITEMS = [
    {
        "key": "sub1",
        "icon": menu_icon("mail-outlined"),
        "label": "导航一",
        "theme": "light",
        "children": [{"key": str(index), "label": f"选项 {index}"} for index in range(1, 4)],
    },
    {"key": "5", "label": "选项五"},
    {"key": "6", "label": "选项六"},
]


def register_callbacks(app):
    @app.callback(
        Output("menu-collapse-demo", "inlineCollapsed"),
        Output("menu-collapse-button", "icon"),
        Input("menu-collapse-button", "n_clicks"),
    )
    def toggle_menu_collapsed(clicks):
        collapsed = bool((clicks or 0) % 2)
        icon = "menu-unfold" if collapsed else "menu-fold"
        return collapsed, dac.Icon(icon=(icon) + "-outlined")

    @app.callback(
        Output("menu-tooltip-demo", "inlineCollapsed"),
        Output("menu-tooltip-demo", "tooltip"),
        Output("menu-tooltip-collapse-button", "icon"),
        Input("menu-tooltip-collapse-button", "n_clicks"),
        Input("menu-tooltip-switch", "checked"),
    )
    def configure_menu_tooltip(clicks, tooltip_enabled):
        collapsed = bool((clicks or 0) % 2)
        icon = "menu-unfold" if collapsed else "menu-fold"
        tooltip_config = {"placement": "left"} if tooltip_enabled else False
        return collapsed, tooltip_config, dac.Icon(icon=(icon) + "-outlined")

    @app.callback(
        Output("menu-single-parent-demo", "openKeys"),
        Output("menu-single-parent-previous", "data"),
        Input("menu-single-parent-demo", "openKeys"),
        State("menu-single-parent-previous", "data"),
    )
    def keep_one_parent_open(open_keys, previous):
        open_keys = open_keys or []
        previous = previous or []
        current = next((key for key in open_keys if key not in previous), None)
        if current is None:
            return open_keys, open_keys
        levels = {"1": 1, "2": 1, "3": 1, "23": 2}
        current_level = levels.get(current, 1)
        filtered = [key for key in open_keys if key == current or levels.get(key, 1) < current_level]
        return filtered, filtered

    app.callback(
        Output("menu-theme-demo", "theme"),
        Input("menu-theme-switch", "checked"),
    )(lambda checked: "dark" if checked else "light")

    @app.callback(
        Output("menu-submenu-theme-demo", "items"),
        Input("menu-submenu-theme-switch", "checked"),
        State("locale", "data"),
    )
    def change_submenu_theme(checked, locale):
        items = [dict(item) for item in SUBMENU_THEME_ITEMS]
        items[0] = {**items[0], "theme": "dark" if checked else "light"}
        return localize_component(items, locale)

    @app.callback(
        Output("menu-switch-demo", "mode"),
        Output("menu-switch-demo", "theme"),
        Input("menu-mode-switch", "checked"),
        Input("menu-style-switch", "checked"),
    )
    def change_menu_mode(mode_checked, theme_checked):
        return ("vertical" if mode_checked else "inline"), ("dark" if theme_checked else "light")

    @app.callback(
        Output("menu-state-output", "children"),
        inputs={
            "active_key": Input("menu-state-demo", "activeKey"),
            "selected_keys": Input("menu-state-demo", "selectedKeys"),
            "open_keys": Input("menu-state-demo", "openKeys"),
            "locale": State("locale", "data"),
        },
    )
    def show_menu_state(active_key, selected_keys, open_keys, locale):
        if normalize_locale(locale) == "en-us":
            return f"Clicked: {active_key or '-'}; selected: {selected_keys or []}; expanded: {open_keys or []}"
        return f"点击：{active_key or '-'}；选择：{selected_keys or []}；展开：{open_keys or []}"
