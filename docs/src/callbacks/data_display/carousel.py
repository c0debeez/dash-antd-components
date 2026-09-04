"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(Output("carousel-placement", "dotPlacement"), Input("carousel-placement-control", "value"))
    def update_carousel_dot_placement(value):
        return value

    @app.callback(Output("carousel-state", "slickGoTo"), Input("carousel-go-to", "value"))
    def go_to_carousel_slide(value):
        return value

    @app.callback(
        Output("carousel-state-output", "code"),
        Input("carousel-state", "previous"),
        Input("carousel-state", "current"),
    )
    def show_carousel_state(previous, current):
        return f"previous={previous}\ncurrent={current}"
