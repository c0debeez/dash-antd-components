"""Filtering and clipboard behavior for the Icon catalog demo."""

from __future__ import annotations

import uuid

from dash import ALL, Input, Output, State

import dash_antd_components as dac

from ...layouts.general.icon.catalog import PAGE_SIZE, catalog_grid, filtered_icons
from ...utils.i18n import localize_component, normalize_locale


def register_callbacks(app):
    @app.callback(
        Output("icon-catalog-pagination", "current"),
        Input("icon-catalog-style", "value"),
        Input("icon-catalog-query", "value"),
        prevent_initial_call=True,
    )
    def reset_catalog_page(_style, _query):
        return 1

    @app.callback(
        Output("icon-catalog-grid", "children"),
        Output("icon-catalog-pagination", "total"),
        Input("icon-catalog-style", "value"),
        Input("icon-catalog-query", "value"),
        Input("icon-catalog-pagination", "current"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def render_catalog(style, query, page, locale):
        records = filtered_icons(style or "all", query or "")
        start = max(0, (min(page or 1, max(1, (len(records) + PAGE_SIZE - 1) // PAGE_SIZE)) - 1) * PAGE_SIZE)
        return localize_component(catalog_grid(records[start : start + PAGE_SIZE]), locale), len(records)

    app.clientside_callback(
        """function(clicks) {
            const trigger = dash_clientside.callback_context.triggered[0];
            if (!trigger || !trigger.value) return window.dash_clientside.no_update;
            const id = JSON.parse(trigger.prop_id.slice(0, -'.n_clicks'.length));
            const name = id.index;
            const code = `from dash_antd_components.icons import ${name}\n\n${name}()`;
            if (!navigator.clipboard?.writeText) {
                return {status: 'error', name, count: trigger.value};
            }
            return navigator.clipboard.writeText(code).then(
                () => ({status: 'success', name, count: trigger.value}),
                () => ({status: 'error', name, count: trigger.value})
            );
        }""",
        Output("icon-catalog-copy-result", "data"),
        Input({"type": "icon-catalog-copy", "index": ALL}, "n_clicks"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("icon-catalog-feedback", "children"),
        Input("icon-catalog-copy-result", "data"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def show_copy_message(result, locale):
        if not result:
            return None
        success = result.get("status") == "success"
        english = normalize_locale(locale) == "en-us"
        if success:
            content = "Python icon factory code copied" if english else "已复制 Python 图标工厂代码"
        else:
            content = "Could not copy icon code" if english else "复制图标代码失败"
        return dac.Message(
            content,
            type="success" if success else "error",
            key=str(uuid.uuid4()),
        )
