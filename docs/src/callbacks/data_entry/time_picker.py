"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(Output("time-picker-controlled-output", "code"), Input("time-picker-controlled", "value"))
    def show_controlled_time(value):
        return f"value={value!r}"

    @app.callback(
        Output("time-picker-state-output", "code"),
        Input("time-picker-state", "value"),
        Input("time-picker-state", "open"),
    )
    def show_time_picker_state(value, open_):
        return f"value={value!r}\nopen={open_!r}"

    @app.callback(
        Output("time-range-picker-state-output", "code"),
        Input("time-range-picker-state", "value"),
        Input("time-range-picker-state", "open"),
    )
    def show_time_range_picker_state(value, open_):
        return f"value={value!r}\nopen={open_!r}"
