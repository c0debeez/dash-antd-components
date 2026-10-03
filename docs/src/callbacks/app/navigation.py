"""Navigation and localized application chrome callbacks."""

from __future__ import annotations

from dash import ClientsideFunction, Input, Output, State, ctx

from ...layouts.app.chrome import (
    breadcrumb,
    direction_switch_icon,
    language_switch_icon,
    theme_menu,
)
from ...utils.catalog import PAGES_BY_KEY
from ...utils.i18n import normalize_locale, text
from ...utils.locale_patch import localized_patch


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
        while not collapsed and page is not None and page.parent:
            open_keys.append(page.parent)
            page = PAGES_BY_KEY[page.parent]
        return key, [key], open_keys

    @app.callback(
        Output("page-header", "items"),
        Output("page-header", "data-locale"),
        Input("route", "data"),
        Input("locale", "data"),
        State("page-header", "items"),
    )
    def sync_breadcrumb(route, locale_value, previous_items):
        key = route_key(route)
        locale = normalize_locale(locale_value)
        items = breadcrumb(app, None if key == "overview" else key, locale)
        if set(ctx.triggered_prop_ids) == {"locale.data"}:
            return localized_patch(previous_items, items), locale
        return items, locale

    @app.callback(
        Output("language-trigger", "icon"),
        Input("locale", "data"),
    )
    def localize_language_icon(locale_value):
        return language_switch_icon(normalize_locale(locale_value))

    app.clientside_callback(
        """function(localeValue, labelsByLocale, chromeByLocale, previousItems, previousLocale) {
            const locale = localeValue === 'en-us' ? 'en-us' : 'zh-cn';
            const labels = labelsByLocale && labelsByLocale[locale];
            const chrome = chromeByLocale && chromeByLocale[locale];
            if (!labels || !chrome || !Array.isArray(previousItems)) {
                return Array(9).fill(dash_clientside.no_update);
            }
            const localize = (items) => {
                let changed = false;
                const next = items.map((item) => {
                    const label = labels[item.key];
                    const children = item.children && localize(item.children);
                    if ((label === undefined || label === item.label) && children === item.children) {
                        return item;
                    }
                    changed = true;
                    return {...item, label: label === undefined ? item.label : label,
                        ...(children ? {children} : {})};
                });
                return changed ? next : items;
            };
            const items = localize(previousItems);
            return [items === previousItems ? dash_clientside.no_update : items,
                previousLocale === locale ? dash_clientside.no_update : locale,
                chrome.language_tooltip, chrome.language_tooltip,
                chrome.search_placeholder, locale, chrome.search_tooltip,
                chrome.search_tooltip, chrome.collapse_menu];
        }""",
        Output("sidebar-menu", "items"),
        Output("sidebar-menu", "data-locale"),
        Output("language-tooltip", "title"),
        Output("language-trigger", "aria-label"),
        Output("search-query", "placeholder"),
        Output("search-query", "data-locale"),
        Output("search-tooltip", "title"),
        Output("search-button-mobile", "aria-label"),
        Output("sider-tooltip", "title"),
        Input("locale", "data"),
        State("sidebar-labels", "data"),
        State("chrome-labels", "data"),
        State("sidebar-menu", "items"),
        State("sidebar-menu", "data-locale"),
    )

    @app.callback(
        Output("direction-tooltip", "title"),
        Output("direction-trigger", "aria-label"),
        Output("direction-trigger", "icon"),
        Output("theme-menu", "menu"),
        Input("preferences", "data"),
        State("locale", "data"),
        State("theme-menu", "menu"),
    )
    def update_appearance_chrome(preferences, locale_value, previous_menu):
        preferences = preferences if isinstance(preferences, dict) else {}
        locale = normalize_locale(preferences.get("locale", locale_value))
        direction = preferences.get("direction", "ltr")
        direction_tooltip = text(
            "direction_rtl_tooltip" if direction == "rtl" else "direction_ltr_tooltip",
            locale,
        )
        return (
            direction_tooltip,
            direction_tooltip,
            direction_switch_icon(direction),
            localized_patch(
                previous_menu,
                theme_menu(
                    locale,
                    preferences.get("theme", "system"),
                    bool(preferences.get("compact", False)),
                    bool(preferences.get("happy", False)),
                ),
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
