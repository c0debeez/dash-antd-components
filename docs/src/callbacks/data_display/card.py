"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(
        Output("card-loading-first", "loading"),
        Output("card-loading-second", "loading"),
        Input("card-loading-switch", "checked"),
    )
    def toggle_card_loading(checked):
        loading = not bool(checked)
        return loading, loading

    @app.callback(Output("card-tabs-first-content", "children"), Input("card-tabs-first", "activeTabKey"))
    def update_first_card_tab(active_key):
        return {"tab1": "内容 1", "tab2": "内容 2"}.get(active_key, "")

    @app.callback(
        Output("card-tabs-second-content", "children"),
        Input("card-tabs-second", "activeTabKey"),
    )
    def update_second_card_tab(active_key):
        return {
            "article": "文章内容",
            "app": "应用内容",
            "project": "项目内容",
        }.get(active_key, "")

    @app.callback(
        Output("card-state-content", "children"),
        Output("card-state-output", "code"),
        Input("card-state", "activeTabKey"),
    )
    def show_card_state(active_key):
        content = {
            "overview": "概览内容",
            "activity": "动态内容",
            "settings": "设置内容",
        }.get(active_key, "")
        return content, f"activeTabKey={active_key!r}"
