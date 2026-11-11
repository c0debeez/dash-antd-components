"""Navigation and localized application chrome callbacks."""

from __future__ import annotations

from dash import ClientsideFunction, Input, Output, State


def register_callbacks(app, *, api_docs_enabled: bool = False) -> None:
    app.clientside_callback(
        """function(route, collapsed, openKeys, items) {
            function ancestorsOf(nodes, key, ancestors) {
                for (const item of nodes || []) {
                    if (item.key === key) return ancestors;
                    const found = ancestorsOf(item.children, key, [...ancestors, item.key]);
                    if (found) return found;
                }
                return null;
            }
            let key = route && route.key;
            const apiDocs = route && route.kind === 'openapi';
            let ancestors = ancestorsOf(items, key, []);
            if (!ancestors) {
                key = 'overview';
                ancestors = [];
            }
            const current = Array.isArray(openKeys) ? openKeys : [];
            const triggered = dash_clientside.callback_context.triggered || [];
            const menuChanged = triggered.length === 1 && triggered[0].prop_id === 'sidebar-menu.openKeys';
            let next = apiDocs ? [] : ancestors;
            if (menuChanged) {
                const latest = current[current.length - 1];
                const parents = latest === undefined ? null : ancestorsOf(items, latest, []);
                next = parents ? [...parents, latest] : [];
            }
            if (!collapsed && JSON.stringify(current) !== JSON.stringify(next)) {
                dash_clientside.set_props('sidebar-menu', {openKeys: next});
            }
            return apiDocs ? ['', [], dash_clientside.no_update] : [key, [key], dash_clientside.no_update];
        }""",
        Output("sidebar-menu", "activeKey"),
        Output("sidebar-menu", "selectedKeys"),
        Output("sidebar-menu", "openKeys"),
        Input("route", "data"),
        Input("sider", "collapsed"),
        Input("sidebar-menu", "openKeys"),
        State("sidebar-menu", "items"),
    )

    if api_docs_enabled:
        app.clientside_callback(
            """function(route, localeValue, labelsByLocale) {
            const locale = localeValue === 'en-us' ? 'en-us' : 'zh-cn';
            const label = labelsByLocale[locale].openapi;
            const active = Boolean(route && route.kind === 'openapi');
            return [label, label, active ? 'page' : 'false'];
        }""",
            Output("header-api-tooltip", "title"),
            Output("header-api-docs", "aria-label"),
            Output("header-api-docs", "aria-current"),
            Input("route", "data"),
            Input("locale", "data"),
            State("sidebar-labels", "data"),
        )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="syncBreadcrumb"),
        Output("page-header", "items"),
        Output("page-header", "data-locale"),
        Input("route", "data"),
        Input("locale", "data"),
        State("navigation-index", "data"),
        State("sidebar-labels", "data"),
        State("page-header", "items"),
    )

    app.clientside_callback(
        r"""function(localeValue, labelsByLocale, chromeByLocale, previousItems, previousLocale, previousIcon) {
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
                    const href = item.href && window.__docsSite && window.__docsSite.locale
                        ? window.__docsSite.prefix + '/' + locale +
                            (item.href.slice(window.__docsSite.prefix.length).replace(/^\/(zh-cn|en-us)(?=\/|$)/, '') || '/')
                        : item.href;
                    if ((label === undefined || label === item.label) && children === item.children && href === item.href) {
                        return item;
                    }
                    changed = true;
                    return {...item, label: label === undefined ? item.label : label,
                        ...(href ? {href} : {}),
                        ...(children ? {children} : {})};
                });
                return changed ? next : items;
            };
            const items = localize(previousItems);
            const icon = previousIcon ? JSON.parse(JSON.stringify(previousIcon)) : null;
            const spans = icon && icon.props && icon.props.children &&
                icon.props.children.props && icon.props.children.props.children;
            if (Array.isArray(spans) && spans.length === 2) {
                spans[0].props.children = locale === 'en-us' ? 'En' : '中';
                spans[1].props.children = locale === 'en-us' ? '中' : 'En';
            }
            return [items === previousItems ? dash_clientside.no_update : items,
                previousLocale === locale ? dash_clientside.no_update : locale,
                chrome.language_tooltip, chrome.language_tooltip,
                chrome.search_placeholder, locale, chrome.search_tooltip,
                chrome.search_tooltip,
                spans ? icon : dash_clientside.no_update];
        }""",
        Output("sidebar-menu", "items"),
        Output("sidebar-menu", "data-locale"),
        Output("language-tooltip", "title"),
        Output("language-trigger", "aria-label"),
        Output("search-query", "placeholder"),
        Output("search-query", "data-locale"),
        Output("search-tooltip", "title"),
        Output("search-button-mobile", "aria-label"),
        Output("language-trigger", "icon"),
        Input("locale", "data"),
        State("sidebar-labels", "data"),
        State("chrome-labels", "data"),
        State("sidebar-menu", "items"),
        State("sidebar-menu", "data-locale"),
        State("language-trigger", "icon"),
    )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="updateAppearanceChrome"),
        Output("direction-tooltip", "title"),
        Output("direction-trigger", "aria-label"),
        Output("direction-trigger", "icon"),
        Output("theme-menu", "menu"),
        Input("preferences", "data"),
        State("locale", "data"),
        State("theme-menu", "menu"),
        State("chrome-labels", "data"),
        State("direction-trigger", "icon"),
    )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="updateThemeBadges"),
        Output("theme-system-badge", "style"),
        Output("theme-light-badge", "style"),
        Output("theme-dark-badge", "style"),
        Output("theme-compact-badge", "style"),
        Output("theme-happy-badge", "style"),
        Input("preferences", "data"),
    )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="toggleSider"),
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
        """function(collapsed, localeValue, chromeByLocale) {
            const locale = localeValue === 'en-us' ? 'en-us' : 'zh-cn';
            const chrome = chromeByLocale && chromeByLocale[locale];
            const label = collapsed ? chrome?.expand_menu : chrome?.collapse_menu;
            return [{
                namespace: 'dash_antd_components',
                type: 'Icon',
                props: {icon: collapsed ? 'menu-unfold-outlined' : 'menu-fold-outlined'}
            }, label || dash_clientside.no_update,
                collapsed ? 'false' : 'true'];
        }""",
        Output("sider-trigger", "icon"),
        Output("sider-trigger", "aria-label"),
        Output("sider-trigger", "aria-expanded"),
        Input("sider", "collapsed"),
        Input("locale", "data"),
        State("chrome-labels", "data"),
    )
