"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(
        Output("pagination-state-output", "children"),
        Input("pagination-state-demo", "current"),
        Input("pagination-state-demo", "pageSize"),
    )
    def show_pagination_state(current, page_size):
        return f"current={current}, pageSize={page_size}"
