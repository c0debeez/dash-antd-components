"""Client-side preference updates and ConfigProvider projection."""

from __future__ import annotations

import json

from dash import Input, Output, State

from ...layouts.app.common import FONT_FAMILY


def register_callbacks(app) -> None:
    app.clientside_callback(
        """function(activeKey, themeClicks, languageClicks, directionClicks, current) {
            const value = Object.assign(
                {theme:'system', compact:false, happy:false, locale:'zh-cn', direction:'ltr'},
                current || {}
            );
            const triggered = dash_clientside.callback_context.triggered_id;
            if (triggered === 'usage-theme-menu' && activeKey === 'theme-system') {
                value.theme = 'system';
                value.systemDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            }
            if (triggered === 'usage-theme-menu' && activeKey === 'theme-light') value.theme = 'light';
            if (triggered === 'usage-theme-menu' && activeKey === 'theme-dark') value.theme = 'dark';
            if (triggered === 'usage-theme-menu' && activeKey === 'theme-compact') value.compact = !value.compact;
            if (triggered === 'usage-theme-menu' && activeKey === 'theme-happy') value.happy = !value.happy;
            if (triggered === 'usage-language-trigger') value.locale = value.locale === 'en-us' ? 'zh-cn' : 'en-us';
            if (triggered === 'usage-direction-trigger') value.direction = value.direction === 'rtl' ? 'ltr' : 'rtl';
            const dark = value.theme === 'dark' || (
                value.theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches
            );
            document.documentElement.classList.toggle('dark', dark);
            document.documentElement.classList.toggle('light', !dark);
            document.documentElement.classList.toggle('compact', Boolean(value.compact));
            document.documentElement.classList.toggle('happy-work', Boolean(value.happy));
            document.documentElement.style.colorScheme = dark ? 'dark' : 'light';
            document.documentElement.dir = value.direction;
            return value;
        }""",
        Output("usage-preferences", "data"),
        Input("usage-theme-menu", "activeKey"),
        Input("usage-theme-menu", "n_clicks"),
        Input("usage-language-trigger", "n_clicks"),
        Input("usage-direction-trigger", "n_clicks"),
        State("usage-preferences", "data"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        """function(value, currentLocale) {
            const locale = value && value.locale === 'en-us' ? 'en-us' : 'zh-cn';
            return locale === currentLocale ? dash_clientside.no_update : locale;
        }""",
        Output("usage-locale", "data"),
        Input("usage-preferences", "data"),
        State("usage-locale", "data"),
    )

    app.clientside_callback(
        """function(value) {
            value = Object.assign(
                {theme:'system', compact:false, happy:false, locale:'zh-cn', direction:'ltr'},
                value || {}
            );
            const media = window.matchMedia('(prefers-color-scheme: dark)');
            const dark = value.theme === 'dark' || (value.theme === 'system' && media.matches);
            const english = value.locale === 'en-us';
            window.__usagePreferences = value;
            if (!window.__usageThemeMediaListener) {
                window.__usageThemeMediaListener = function(event) {
                    const current = window.__usagePreferences || {};
                    if (current.theme !== 'system') return;
                    const next = Object.assign({}, current, {systemDark: event.matches});
                    window.__usagePreferences = next;
                    dash_clientside.set_props('usage-preferences', {data: next});
                };
                media.addEventListener('change', window.__usageThemeMediaListener);
            }
            document.documentElement.classList.toggle('dark', dark);
            document.documentElement.classList.toggle('light', !dark);
            document.documentElement.classList.toggle('compact', Boolean(value.compact));
            document.documentElement.classList.toggle('happy-work', Boolean(value.happy));
            document.documentElement.style.colorScheme = dark ? 'dark' : 'light';
            document.documentElement.lang = value.locale;
            document.documentElement.dir = value.direction;
            document.title = english ? 'Dash Ant Design Documentation' : 'Dash Ant Design 组件文档';
            const theme = {token: {fontFamily: __FONT_FAMILY__}};
            if (dark) {
                Object.assign(theme.token, {
                    colorBgBase: '#101723',
                    colorBgLayout: '#111825',
                    colorBgContainer: '#172131',
                    colorBgElevated: '#1b2738',
                    colorBorder: '#3a4c65',
                    colorBorderSecondary: '#2d3e55',
                    colorText: '#e6ecf4',
                    colorTextSecondary: '#aab9cb',
                });
            }
            const algorithms = [];
            if (dark) algorithms.push('dark');
            if (value.compact) algorithms.push('compact');
            if (algorithms.length === 1) theme.algorithm = algorithms[0];
            if (algorithms.length > 1) theme.algorithm = algorithms;
            return [theme, dark ? 'dark' : 'light', dark ? 'dark' : 'light', value.direction, value.locale, !value.happy];
        }""".replace("__FONT_FAMILY__", json.dumps(FONT_FAMILY)),
        Output("usage-config-provider", "theme"),
        Output("usage-demo-code-prism", "theme"),
        Output("usage-demo-js-prism", "theme"),
        Output("usage-config-provider", "direction"),
        Output("usage-config-provider", "locale"),
        Output("usage-happy-provider", "disabled"),
        Input("usage-preferences", "data"),
    )
