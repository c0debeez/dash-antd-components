"""Client-side preference updates and ConfigProvider projection."""

from __future__ import annotations

import json

from dash import Input, Output, State

from ...utils.theme import DOCS_DARK_THEME, DOCS_LIGHT_THEME


def register_callbacks(app) -> None:
    app.clientside_callback(
        r"""function(activeKey, themeClicks, languageClicks, directionClicks, current) {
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
            if (triggered === 'language-trigger') {
                value.locale = value.locale === 'en-us' ? 'zh-cn' : 'en-us';
                if (window.__docsSite) {
                    window.__docsSite.locale = value.locale;
                    const prefix = window.__docsSite.prefix || '';
                    const path = window.location.pathname.slice(prefix.length)
                        .replace(/^\/(zh-cn|en-us)(?=\/|$)/, '') || '/';
                    dash_clientside.set_props('location', {pathname: prefix + '/' + value.locale + path});
                }
            }
            if (triggered === 'direction-trigger') value.direction = value.direction === 'rtl' ? 'ltr' : 'rtl';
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
        """async function(value) {
            value = Object.assign(
                {theme:'system', compact:false, happy:false, locale:'zh-cn', direction:'ltr'},
                value || {}
            );
            const media = window.matchMedia('(prefers-color-scheme: dark)');
            const storedTheme = window.localStorage.theme;
            const effectiveTheme = storedTheme === 'dark' || storedTheme === 'light' ? storedTheme : value.theme;
            const dark = effectiveTheme === 'dark' || (effectiveTheme === 'system' && media.matches);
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
            const theme = dark ? __DOCS_DARK_THEME__ : __DOCS_LIGHT_THEME__;
            const algorithms = [];
            if (dark) algorithms.push('dark');
            if (value.compact) algorithms.push('compact');
            if (algorithms.length === 1) theme.algorithm = algorithms[0];
            if (algorithms.length > 1) theme.algorithm = algorithms;
            const noUpdate = dash_clientside.no_update;
            const siderTheme = dark ? 'dark' : 'light';
            const revision = window.__docsThemeRevision = (window.__docsThemeRevision || 0) + 1;
            const animate = window.__docsThemeInitialized &&
                document.documentElement.classList.contains('dark') !== dark;
            let applied = false;
            // Readiness and revision are per page, never persisted as user preferences.
            const update = function() {
                if (revision !== window.__docsThemeRevision || applied) return;
                applied = true;
                document.documentElement.classList.toggle('dark', dark);
                document.documentElement.classList.toggle('light', !dark);
                document.documentElement.classList.toggle('compact', Boolean(value.compact));
                document.documentElement.classList.toggle('happy-work', Boolean(value.happy));
                document.documentElement.style.colorScheme = dark ? 'dark' : 'light';
                document.documentElement.lang = value.locale;
                document.documentElement.dir = value.direction;
                dash_clientside.set_props('config-provider', {
                    theme, direction: value.direction, locale: value.locale
                });
                dash_clientside.set_props('happy-provider', {disabled: !value.happy});
                dash_clientside.set_props('sider', {theme: siderTheme});
                window.__docsThemeInitialized = true;
            };
            const runTransition = window.dash_antd_components?.runTransition;
            if (animate && runTransition) {
                const rect = document.getElementById('theme-trigger')?.getBoundingClientRect();
                const origin = rect && {x: rect.left + rect.width / 2, y: rect.top + rect.height / 2};
                try {
                    await runTransition('docs-theme-transition', update, {origin, reverse: dark});
                } catch (error) {
                    // A not-yet-mounted controller must not prevent a preference update.
                    if (applied) throw error;
                    window.ReactDOM.flushSync(update);
                }
            } else {
                window.ReactDOM.flushSync(update);
            }
            return [noUpdate, noUpdate, noUpdate, noUpdate, noUpdate];
        }""".replace("__DOCS_DARK_THEME__", json.dumps(DOCS_DARK_THEME)).replace(
            "__DOCS_LIGHT_THEME__", json.dumps(DOCS_LIGHT_THEME)
        ),
        Output("config-provider", "theme"),
        Output("config-provider", "direction"),
        Output("config-provider", "locale"),
        Output("happy-provider", "disabled"),
        Output("sider", "theme"),
        Input("preferences", "data"),
    )
