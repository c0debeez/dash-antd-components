"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(Output("tag-close-output", "code"), Input("tag-close-control", "n_close"))
    def show_tag_close(n_close):
        return f"n_close={n_close or 0}"

    @app.callback(
        Output("tag-checkable-output", "code"),
        Input("tag-checkable", "checked"),
    )
    def show_checkable_tag(checked):
        return f"checked={checked!r}"

    @app.callback(
        Output("tag-group-output", "code"),
        Input("tag-group-single", "value"),
    )
    def show_tag_group(value):
        return f"value={value!r}"

    @app.callback(
        Output("tag-state-output", "code"),
        Input("tag-state", "value"),
    )
    def show_tag_state(value):
        return f"value={value!r}"
