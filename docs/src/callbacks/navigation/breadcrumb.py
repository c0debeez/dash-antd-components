"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

from ...utils.i18n import localize_component


def register_callbacks(app):
    @app.callback(
        Output("breadcrumb-click-output", "children"),
        Input("breadcrumb-click-demo", "activeKey"),
        Input("breadcrumb-click-demo", "n_clicks"),
        State("locale", "data"),
    )
    def show_clicked_breadcrumb(active_key, count, locale):
        if not active_key:
            return localize_component("尚未点击", locale)
        return f"activeKey={active_key}, n_clicks={count}"
