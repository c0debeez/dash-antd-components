"""Navigation and localized application chrome callbacks."""

from __future__ import annotations

from dash import ClientsideFunction, Input, Output, State

from ...layouts.app.chrome import (
    breadcrumb,
    direction_switch_icon,
    language_switch_icon,
    sidebar_items,
    theme_menu,
)
from ...utils.catalog import PAGES_BY_KEY
from ...utils.i18n import normalize_locale, text


def route_key(route) -> str:
    key = (route or {}).get("key")
    return key if key in PAGES_BY_KEY else "overview"


def register_callbacks(app) -> None:
    @app.callback(
        Output("sidebar-menu", "activeKey"),
        Output("sidebar-menu", "selectedKeys"),
        Output("sidebar-menu", "openKeys"),
        Input("route", "data"),
        Input("sider", "collapsed"),
    )
    def sync_navigation(route, collapsed):
        key = route_key(route)
        page = PAGES_BY_KEY.get(key)
        open_keys = [] if collapsed or page is None else [f"group-{page.category}"]
        return key, [key], open_keys

    @app.callback(
        Output("page-header", "items"),
        Output("page-header", "data-locale"),
        Input("route", "data"),
        Input("locale", "data"),
    )
    def sync_breadcrumb(route, locale_value):
        key = route_key(route)
        locale = normalize_locale(locale_value)
        return breadcrumb(app, None if key == "overview" else key, locale), locale

    @app.callback(
        Output("sidebar-menu", "items"),
        Output("sidebar-menu", "data-locale"),
        Output("sider", "data-locale"),
        Output("language-tooltip", "title"),
        Output("language-trigger", "aria-label"),
        Output("language-trigger", "icon"),
        Output("search-query", "placeholder"),
        Output("search-query", "data-locale"),
        Output("search-tooltip", "title"),
        Output("search-button-mobile", "aria-label"),
        Output("sider-tooltip", "title"),
        Input("locale", "data"),
    )
    def localize_chrome(locale_value):
        locale = normalize_locale(locale_value)
        language_tooltip = text("language_tooltip", locale)
        search_tooltip = text("search_tooltip", locale)
        return (
            sidebar_items(app, locale),
            locale,
            locale,
            language_tooltip,
            language_tooltip,
            language_switch_icon(locale),
            text("search_placeholder", locale),
            locale,
            search_tooltip,
            search_tooltip,
            text("collapse_menu", locale),
        )

    @app.callback(
        Output("direction-tooltip", "title"),
        Output("direction-trigger", "aria-label"),
        Output("direction-trigger", "icon"),
        Output("theme-menu", "menu"),
        Input("preferences", "data"),
        State("locale", "data"),
    )
    def update_appearance_chrome(preferences, locale_value):
        preferences = preferences if isinstance(preferences, dict) else {}
        locale = normalize_locale(locale_value)
        direction = preferences.get("direction", "ltr")
        direction_tooltip = text(
            "direction_rtl_tooltip" if direction == "rtl" else "direction_ltr_tooltip",
            locale,
        )
        return (
            direction_tooltip,
            direction_tooltip,
            direction_switch_icon(direction),
            theme_menu(
                locale,
                preferences.get("theme", "system"),
                bool(preferences.get("compact", False)),
                bool(preferences.get("happy", False)),
            ),
        )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="toggleSider"),
        Output("sider", "collapsed"),
        Input("sider-trigger", "n_clicks"),
        State("sider", "collapsed"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="toggleMobileSearch"),
        Output("search-button-mobile", "aria-expanded"),
        Input("search-button-mobile", "n_clicks"),
        State("search-button-mobile", "aria-expanded"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        """function(collapsed) {
            return {
                namespace: 'dash_antd_components',
                type: 'Icon',
                props: {icon: collapsed ? 'right-outlined' : 'left-outlined'}
            };
        }""",
        Output("sider-trigger", "icon"),
        Input("sider", "collapsed"),
    )
