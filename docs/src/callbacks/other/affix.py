"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(
        Output("affix-change-output", "code"),
        Input("affix-change", "affixed"),
    )
    def show_affix_change(affixed):
        return f"affixed={bool(affixed)}"

    @app.callback(
        Output("affix-offset", "offsetTop"),
        Output("affix-offset-output", "code"),
        Input("affix-offset-control", "value"),
        Input("affix-offset", "affixed"),
    )
    def update_affix_offset(offset, affixed):
        offset = offset if offset is not None else 40
        return offset, f"offsetTop={offset}\naffixed={bool(affixed)}"
