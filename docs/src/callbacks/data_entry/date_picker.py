"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output

import dash_antd_components as dac


def register_callbacks(app):
    @app.callback(Output("date-picker-switch-output", "children"), Input("date-picker-switch-type", "value"))
    def switch_picker_type(picker):
        if picker == "time":
            return dac.TimePicker()
        return dac.DatePicker(picker=picker)

    @app.callback(
        Output("date-picker-state-output", "code"),
        Input("date-picker-state", "value"),
        Input("date-picker-state", "open"),
    )
    def show_date_picker_state(value, open_):
        return f"value={value!r}\nopen={open_!r}"

    @app.callback(
        Output("date-range-picker-state-output", "code"),
        Input("date-range-picker-state", "value"),
        Input("date-range-picker-state", "open"),
    )
    def show_date_range_picker_state(value, open_):
        return f"value={value!r}\nopen={open_!r}"
