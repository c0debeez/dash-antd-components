"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from datetime import date, timedelta
from inspect import getsource

from dash import Input, Output, State, ctx, no_update

import dash_antd_components as dac


def register_external_panel(app, name):
    picker = f"date-external-{name}"
    menu = f"{picker}-menu"

    @app.callback(
        Output(f"{picker}-label", "children"),
        Output(picker, "open"),
        Input(menu, "n_clicks"),
        Input(picker, "value"),
        State(menu, "activeKey"),
        prevent_initial_call=True,
    )
    def choose_external_date(_, value, key):
        if ctx.triggered_id == menu:
            if key == "custom":
                return no_update, True
            today = date.today()
            if name == "range":
                return f"{today} ~ {today + timedelta(days=int(key))}", False
            return str(today + timedelta(days=int(key))), False
        return (" ~ ".join(value) if isinstance(value, list) else value) or no_update, False


EXTERNAL_PANEL_CALLBACK = (
    getsource(register_external_panel) + '\nregister_external_panel(app, "single")\nregister_external_panel(app, "range")'
)


def register_callbacks(app):
    register_external_panel(app, "single")
    register_external_panel(app, "range")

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
