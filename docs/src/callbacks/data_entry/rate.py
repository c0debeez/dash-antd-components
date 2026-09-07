"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

from ...utils.i18n import localize_component, normalize_locale

RATE_DESCRIPTIONS = ["糟糕", "失望", "一般", "满意", "惊喜"]


def register_callbacks(app):
    @app.callback(
        Output("rate-copywriting-text", "children"),
        Input("rate-copywriting", "value"),
        State("usage-preferences", "data"),
    )
    def show_rate_copywriting(value, preferences):
        if not value:
            return ""
        index = min(max(int(value) - 1, 0), len(RATE_DESCRIPTIONS) - 1)
        return localize_component(RATE_DESCRIPTIONS[index], normalize_locale(preferences))

    @app.callback(
        Output("rate-state-output", "code"),
        Input("rate-state", "value"),
        Input("rate-state", "hoverValue"),
        Input("rate-state", "n_blur"),
    )
    def show_rate_state(value, hover_value, n_blur):
        return f"value={value!r}\nhoverValue={hover_value!r}\nn_blur={n_blur or 0}"
