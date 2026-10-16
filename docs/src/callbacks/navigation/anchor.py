"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

from ...utils.i18n import localize_component


def register_callbacks(app):
    @app.callback(
        Output("anchor-click-output", "children"),
        Input("anchor-click-demo", "clickedLink"),
        Input("anchor-click-demo", "n_clicks"),
        State("locale", "data"),
    )
    def show_clicked_anchor(clicked_link, count, locale):
        if not clicked_link:
            return localize_component("尚未点击", locale)
        return f"clickedLink={clicked_link}, n_clicks={count}"

    @app.callback(
        Output("anchor-change-output", "code"),
        Input("anchor-change-demo", "activeLink"),
    )
    def show_active_anchor(active_link):
        return f"activeLink={active_link or '-'}"
