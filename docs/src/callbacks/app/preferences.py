"""Client-side preference updates and ConfigProvider projection."""

from __future__ import annotations

import json

from dash import Input, Output, State

from ...layouts.app.common import DARK_THEME, LIGHT_THEME


def register_callbacks(app) -> None:
    app.clientside_callback(
        """function(activeKey, themeClicks, languageClicks, directionClicks, current) {
            const value = Object.assign(
                {theme:'system', compact:false, happy:false, locale:'zh-cn', direction:'ltr'},
                current || {}
            );
            const triggered = dash_clientside.callback_context.triggered_id;
            if (triggered === 'theme-menu' && activeKey === 'theme-system') {
                value.theme = 'system';
                value.systemDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
                window.localStorage.removeItem('theme');
            }
            if (triggered === 'theme-menu' && activeKey === 'theme-light') {
                value.theme = 'light';
                window.localStorage.theme = 'light';
            }
            if (triggered === 'theme-menu' && activeKey === 'theme-dark') {
                value.theme = 'dark';
                window.localStorage.theme = 'dark';
            }
            if (triggered === 'theme-menu' && activeKey === 'theme-compact') value.compact = !value.compact;
            if (triggered === 'theme-menu' && activeKey === 'theme-happy') value.happy = !value.happy;
            if (triggered === 'language-trigger') value.locale = value.locale === 'en-us' ? 'zh-cn' : 'en-us';
            if (triggered === 'direction-trigger') value.direction = value.direction === 'rtl' ? 'ltr' : 'rtl';
            const dark = value.theme === 'dark' || (
                value.theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches
            );
            document.documentElement.classList.toggle('dark', dark);
            document.documentElement.classList.toggle('light', !dark);
            document.documentElement.classList.toggle('compact', Boolean(value.compact));
            document.documentElement.classList.toggle('happy-work', Boolean(value.happy));
            document.documentElement.style.colorScheme = dark ? 'dark' : 'light';
            document.documentElement.style.backgroundColor = dark ? '#111825' : '#f5f5f5';
            document.documentElement.dir = value.direction;
            return value;
        }""",
        Output("preferences", "data"),
        Input("theme-menu", "activeKey"),
        Input("theme-menu", "n_clicks"),
        Input("language-trigger", "n_clicks"),
        Input("direction-trigger", "n_clicks"),
        State("preferences", "data"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        """function(value, currentLocale) {
            const locale = value && value.locale === 'en-us' ? 'en-us' : 'zh-cn';
            return locale === currentLocale ? dash_clientside.no_update : locale;
        }""",
        Output("locale", "data"),
        Input("preferences", "data"),
        State("locale", "data"),
    )

    app.clientside_callback(
        """function(value) {
            value = Object.assign(
                {theme:'system', compact:false, happy:false, locale:'zh-cn', direction:'ltr'},
                value || {}
            );
            const media = window.matchMedia('(prefers-color-scheme: dark)');
            const storedTheme = window.localStorage.theme;
            const effectiveTheme = storedTheme === 'dark' || storedTheme === 'light' ? storedTheme : value.theme;
            const dark = effectiveTheme === 'dark' || (effectiveTheme === 'system' && media.matches);
            const english = value.locale === 'en-us';
            window.__usagePreferences = value;
            if (!window.__usageThemeMediaListener) {
                window.__usageThemeMediaListener = function(event) {
                    const current = window.__usagePreferences || {};
                    if (current.theme !== 'system') return;
                    const next = Object.assign({}, current, {systemDark: event.matches});
                    window.__usagePreferences = next;
                    dash_clientside.set_props('preferences', {data: next});
                };
                media.addEventListener('change', window.__usageThemeMediaListener);
            }
            document.documentElement.classList.toggle('dark', dark);
            document.documentElement.classList.toggle('light', !dark);
            document.documentElement.classList.toggle('compact', Boolean(value.compact));
            document.documentElement.classList.toggle('happy-work', Boolean(value.happy));
            document.documentElement.style.colorScheme = dark ? 'dark' : 'light';
            document.documentElement.style.backgroundColor = dark ? '#111825' : '#f5f5f5';
            document.documentElement.lang = value.locale;
            document.documentElement.dir = value.direction;
            document.title = english ? 'Dash Ant Design Documentation' : 'Dash Ant Design 组件文档';
            const baseTheme = dark ? __DARK_THEME__ : __LIGHT_THEME__;
            const theme = {token: Object.assign({}, baseTheme.token)};
            const algorithms = [];
            if (dark) algorithms.push('dark');
            if (value.compact) algorithms.push('compact');
            if (algorithms.length === 1) theme.algorithm = algorithms[0];
            if (algorithms.length > 1) theme.algorithm = algorithms;
            return [theme, value.direction, value.locale, !value.happy, dark ? 'dark' : 'light'];
        }""".replace("__LIGHT_THEME__", json.dumps(LIGHT_THEME)).replace("__DARK_THEME__", json.dumps(DARK_THEME)),
        Output("config-provider", "theme"),
        Output("config-provider", "direction"),
        Output("config-provider", "locale"),
        Output("happy-provider", "disabled"),
        Output("sider", "theme"),
        Input("preferences", "data"),
    )
