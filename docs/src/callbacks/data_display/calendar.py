"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State, no_update


def register_callbacks(app):
    @app.callback(
        Output("calendar-select-panel", "children"),
        Output("calendar-select-alert", "title"),
        Input("calendar-select", "value"),
        Input("calendar-select", "selectSource"),
        State("calendar-select-labels", "data"),
    )
    def show_calendar_selection(value, source, labels):
        selected = f"{labels['selected']}: {value}" if source == "date" else no_update
        return f"{labels['panel']}: {value}", selected

    @app.callback(
        Output("calendar-state-output", "code"),
        inputs={
            "value": Input("calendar-state", "value"),
            "mode": Input("calendar-state", "mode"),
            "source": Input("calendar-state", "selectSource"),
        },
    )
    def show_calendar_state(value, mode, source):
        return f"value={value!r}\nmode={mode!r}\nselectSource={source!r}"
