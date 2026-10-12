"""Client-side preference updates and ConfigProvider projection."""

from __future__ import annotations

import json

from dash import Input, Output, State

from ...utils.fonts import DOCS_FONT_TOKENS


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
        """function(value, currentTheme, currentDirection, currentLocale, currentHappyDisabled, currentSiderTheme) {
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
            document.documentElement.lang = value.locale;
            document.documentElement.dir = value.direction;
            document.title = english ? 'Dash Antd Components Documentation' : 'Dash Antd Components 组件文档';
            const fontTokens = __DOCS_FONT_TOKENS__;
            const theme = {token: {...fontTokens, colorBgLayout: '#f7f9fc'}};
            const algorithms = [];
            if (dark) algorithms.push('dark');
            if (value.compact) algorithms.push('compact');
            if (algorithms.length === 1) theme.algorithm = algorithms[0];
            if (algorithms.length > 1) theme.algorithm = algorithms;
            if (dark) {
                theme.token = {
                    ...fontTokens,
                    colorPrimary: '#2f81f7',
                    colorBgBase: '#0b1018',
                    colorBgLayout: '#0b1018',
                    colorBgContainer: '#101723',
                    colorBgElevated: '#172235',
                    colorBorder: '#2d3e55',
                    colorBorderSecondary: '#263347',
                    colorText: '#e6ecf4',
                    colorTextSecondary: '#aab9cb',
                    colorTextTertiary: '#8193ac',
                };
                theme.components = {
                    Layout: {
                        bodyBg: '#0b1018',
                        headerBg: 'transparent',
                        lightSiderBg: '#06090e',
                        siderBg: '#06090e',
                    },
                    Menu: {
                        itemBg: '#06090e',
                        subMenuItemBg: '#06090e',
                        itemColor: '#aab9cb',
                        itemHoverBg: '#111c2c',
                        itemSelectedBg: '#0e2a53',
                        itemSelectedColor: '#4b99ff',
                        darkItemBg: '#06090e',
                        darkItemColor: '#aab9cb',
                        darkItemHoverBg: '#111c2c',
                        darkItemSelectedBg: '#0e2a53',
                        darkItemSelectedColor: '#4b99ff',
                        darkPopupBg: '#101723',
                    },
                    Input: {
                        activeBg: '#101723',
                        hoverBg: '#101723',
                        activeBorderColor: '#4777c5',
                        hoverBorderColor: '#476388',
                    },
                };
            }
            const noUpdate = dash_clientside.no_update;
            const siderTheme = dark ? 'dark' : 'light';
            return [JSON.stringify(theme) === JSON.stringify(currentTheme) ? noUpdate : theme,
                value.direction === currentDirection ? noUpdate : value.direction,
                value.locale === currentLocale ? noUpdate : value.locale,
                !value.happy === currentHappyDisabled ? noUpdate : !value.happy,
                siderTheme === currentSiderTheme ? noUpdate : siderTheme];
        }""".replace("__DOCS_FONT_TOKENS__", json.dumps(DOCS_FONT_TOKENS)),
        Output("config-provider", "theme"),
        Output("config-provider", "direction"),
        Output("config-provider", "locale"),
        Output("happy-provider", "disabled"),
        Output("sider", "theme"),
        Input("preferences", "data"),
        State("config-provider", "theme"),
        State("config-provider", "direction"),
        State("config-provider", "locale"),
        State("happy-provider", "disabled"),
        State("sider", "theme"),
    )
