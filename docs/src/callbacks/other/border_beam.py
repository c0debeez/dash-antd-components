"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output

from ...layouts.other.border_beam.layout import register_gradient


def register_callbacks(app):
    register_gradient(app)

    @app.callback(
        Output("border-beam-dash", "duration"),
        Output("border-beam-dash", "size"),
        Output("border-beam-dash", "color"),
        Output("border-beam-state", "code"),
        inputs={
            "duration": Input("border-beam-duration", "value"),
            "size": Input("border-beam-size", "value"),
            "color": Input("border-beam-color", "value"),
        },
    )
    def configure_border_beam(duration, size, color):
        state = f"duration={duration}, size={size}, color={color}"
        return duration, size, color, state
