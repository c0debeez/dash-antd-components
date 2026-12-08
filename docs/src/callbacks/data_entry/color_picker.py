"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from inspect import getsource

from dash import Input, Output, State

PANEL_PRIMARY_JS = """function (color, presets) {
    if (!color) return [window.dash_clientside.no_update, window.dash_clientside.no_update];
    const canvas = document.createElement("canvas");
    const context = canvas.getContext("2d");
    context.fillStyle = color;
    const hex = context.fillStyle.slice(1);
    const rgb = [0, 2, 4].map(offset => parseInt(hex.slice(offset, offset + 2), 16));
    const shades = [-.9, -.75, -.6, -.45, -.25, 0, .15, .30, .45, .60].map(weight =>
        "rgb(" + rgb.map(channel => Math.round(
            channel + ((weight < 0 ? 255 : 0) - channel) * Math.abs(weight)
        )).join(", ") + ")"
    );
    return [{token: {colorPrimary: color}}, [{...presets[0], colors: shades}, ...presets.slice(1)]];
}"""


def register_panel_primary(app):
    app.clientside_callback(
        PANEL_PRIMARY_JS,
        Output("color-picker-panel-theme", "theme"),
        Output("color-picker-panel-horizontal", "presets"),
        Input("color-picker-panel-primary", "value"),
        State("color-picker-panel-presets", "data"),
        prevent_initial_call=True,
    )


PANEL_PRIMARY_CALLBACK = (
    f"PANEL_PRIMARY_JS = {PANEL_PRIMARY_JS!r}\n\n" + getsource(register_panel_primary) + "\nregister_panel_primary(app)"
)


def register_callbacks(app):
    register_panel_primary(app)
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
