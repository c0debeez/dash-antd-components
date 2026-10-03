"""Callbacks for the Highlight documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    app.callback(
        Output("highlight-options-code", "theme"),
        Input("highlight-theme", "value"),
    )(lambda theme: theme)
