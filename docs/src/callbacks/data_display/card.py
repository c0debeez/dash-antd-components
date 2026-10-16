"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

from ...utils.i18n import localize_component


def register_callbacks(app):
    @app.callback(
        Output("card-loading-first", "loading"),
        Output("card-loading-second", "loading"),
        Input("card-loading-switch", "checked"),
    )
    def toggle_card_loading(checked):
        loading = not bool(checked)
        return loading, loading

    @app.callback(
        Output("card-tabs-first-content", "children"),
        Input("card-tabs-first", "activeTabKey"),
        State("locale", "data"),
    )
    def update_first_card_tab(active_key, locale):
        return localize_component({"tab1": "内容 1", "tab2": "内容 2"}.get(active_key, ""), locale)

    @app.callback(
        Output("card-tabs-second-content", "children"),
        Input("card-tabs-second", "activeTabKey"),
        State("locale", "data"),
    )
    def update_second_card_tab(active_key, locale):
        return localize_component(
            {
                "article": "文章内容",
                "app": "应用内容",
                "project": "项目内容",
            }.get(active_key, ""),
            locale,
        )

    @app.callback(
        Output("card-state-content", "children"),
        Output("card-state-output", "code"),
        Input("card-state", "activeTabKey"),
        State("locale", "data"),
    )
    def show_card_state(active_key, locale):
        content = {
            "overview": "概览内容",
            "activity": "动态内容",
            "settings": "设置内容",
        }.get(active_key, "")
        return localize_component(content, locale), f"activeTabKey={active_key!r}"
