"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    app.clientside_callback(
        "function (value) { return value === 'vertical'; }",
        Output("flex-basic-preview", "vertical"),
        Input("flex-basic-orientation", "value"),
    )
    app.clientside_callback(
        "function (justify, align) { return [justify, align]; }",
        Output("flex-align-preview", "justify"),
        Output("flex-align-preview", "align"),
        Input("flex-align-justify", "value"),
        Input("flex-align-items", "value"),
    )
    app.clientside_callback(
        """function (size, customSize) {
            return [
                size === "customize" ? customSize : size,
                size === "customize" ? {} : { display: "none" }
            ];
        }""",
        Output("flex-gap-preview", "gap"),
        Output("flex-gap-slider", "style"),
        Input("flex-gap-size", "value"),
        Input("flex-gap-slider", "value"),
    )
