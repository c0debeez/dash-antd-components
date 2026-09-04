"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(
        Output("anchor-click-output", "children"),
        Input("anchor-click-demo", "clickedLink"),
        Input("anchor-click-demo", "n_clicks"),
    )
    def show_clicked_anchor(clicked_link, count):
        if not clicked_link:
            return "尚未点击"
        return f"clickedLink={clicked_link}, n_clicks={count}"

    @app.callback(
        Output("anchor-change-output", "code"),
        Input("anchor-change-demo", "activeLink"),
    )
    def show_active_anchor(active_link):
        return f"activeLink={active_link or '-'}"
