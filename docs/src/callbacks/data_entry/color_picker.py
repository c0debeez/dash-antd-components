"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State


def register_callbacks(app):
    app.clientside_callback(
        """
        function (_nChanges, value) {
            return value;
        }
        """,
        Output("color-picker-controlled-change", "value"),
        Input("color-picker-controlled-change", "value"),
        State("color-picker-controlled-change", "value"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("color-picker-controlled-complete", "value"),
        Input("color-picker-controlled-complete", "completeValue"),
        State("color-picker-controlled-complete", "completeValue"),
        prevent_initial_call=True,
    )
    def sync_completed_color(_, complete_value):
        return complete_value

    @app.callback(
        Output("color-picker-trigger-button", "style"),
        Output("color-picker-trigger-value", "children"),
        Input("color-picker-custom-trigger", "value"),
    )
    def update_color_trigger(value):
        return {"background": value}, value

    @app.callback(
        Output("color-picker-state-output", "code"),
        Input("color-picker-state", "value"),
        Input("color-picker-state", "completeValue"),
        Input("color-picker-state", "format"),
        Input("color-picker-state", "open"),
    )
    def show_color_picker_state(value, complete_value, format_, open_):
        return f"value={value!r}\ncompleteValue={complete_value!r}\nformat={format_!r}\nopen={open_!r}"
