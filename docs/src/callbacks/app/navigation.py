"""Navigation and localized application chrome callbacks."""

from __future__ import annotations

from dash import ClientsideFunction, Input, Output, State

from ...layouts.app.chrome import (
    _breadcrumb,
    _direction_switch_icon,
    _language_switch_icon,
    _sidebar_items,
    _theme_menu,
)
from ...utils.catalog import PAGES_BY_KEY
from ...utils.i18n import normalize_locale, text


def _route_key(route) -> str:
    key = (route or {}).get("key")
    return key if key in PAGES_BY_KEY else "overview"


def register_callbacks(app) -> None:
    @app.callback(
        Output("usage-sidebar-menu", "activeKey"),
        Output("usage-sidebar-menu", "selectedKeys"),
        Output("usage-sidebar-menu", "openKeys"),
        Input("usage-route", "data"),
        Input("usage-sider", "collapsed"),
    )
    def sync_navigation(route, collapsed):
        key = _route_key(route)
        page = PAGES_BY_KEY.get(key)
        open_keys = [] if collapsed or page is None else [f"group-{page.category}"]
        root_page = page
        while root_page and root_page.parent:
            root_page = PAGES_BY_KEY[root_page.parent]
        if root_page and root_page.subgroup:
            open_keys.append(f"group-{root_page.category}-{root_page.subgroup}")
        return key, [key], open_keys

    @app.callback(
        Output("page-header", "items"),
        Input("usage-route", "data"),
        Input("usage-locale", "data"),
    )
    def sync_breadcrumb(route, locale_value):
        key = _route_key(route)
        return _breadcrumb(app, None if key == "overview" else key, normalize_locale(locale_value))

    @app.callback(
        Output("usage-sidebar-menu", "items"),
        Output("usage-language-tooltip", "title"),
        Output("usage-language-trigger", "aria-label"),
        Output("usage-language-trigger", "icon"),
        Output("usage-search-query", "placeholder"),
        Output("usage-search-tooltip", "title"),
        Output("usage-search-button-mobile", "aria-label"),
        Output("usage-sider-tooltip", "title"),
        Input("usage-locale", "data"),
    )
    def localize_chrome(locale_value):
        locale = normalize_locale(locale_value)
        language_tooltip = text("language_tooltip", locale)
        search_tooltip = text("search_tooltip", locale)
        return (
            _sidebar_items(app, locale),
            language_tooltip,
            language_tooltip,
            _language_switch_icon(locale),
            text("search_placeholder", locale),
            search_tooltip,
            search_tooltip,
            text("collapse_menu", locale),
        )

    @app.callback(
        Output("usage-direction-tooltip", "title"),
        Output("usage-direction-trigger", "aria-label"),
        Output("usage-direction-trigger", "icon"),
        Output("usage-theme-menu", "menu"),
        Input("usage-preferences", "data"),
        State("usage-locale", "data"),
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
            _direction_switch_icon(direction),
            _theme_menu(
                locale,
                preferences.get("theme", "system"),
                bool(preferences.get("compact", False)),
                bool(preferences.get("happy", False)),
            ),
        )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="toggleSider"),
        Output("usage-sider", "collapsed"),
        Input("usage-sider-trigger", "n_clicks"),
        State("usage-sider", "collapsed"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="toggleMobileSearch"),
        Output("usage-search-button-mobile", "aria-expanded"),
        Input("usage-search-button-mobile", "n_clicks"),
        State("usage-search-button-mobile", "aria-expanded"),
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
        Output("usage-sider-trigger", "icon"),
        Input("usage-sider", "collapsed"),
    )
