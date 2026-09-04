"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    app.callback(
        Output("prism-options-code", "theme"),
        Input("prism-theme", "value"),
    )(lambda theme: theme)
