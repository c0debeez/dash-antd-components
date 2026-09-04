"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    app.callback(
        Output("happy-provider-controlled", "disabled"),
        Input("happy-provider-enabled", "checked"),
    )(lambda enabled: not enabled)
