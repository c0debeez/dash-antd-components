"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(Output("timeline-reverse", "reverse"), Input("timeline-reverse-button", "n_clicks"))
    def toggle_timeline_reverse(n_clicks):
        return bool((n_clicks or 0) % 2)

    @app.callback(Output("timeline-title", "mode"), Input("timeline-title-mode", "value"))
    def update_timeline_title_mode(mode):
        return mode

    @app.callback(
        Output("timeline-state", "mode"),
        Output("timeline-state", "reverse"),
        Output("timeline-state-output", "code"),
        Input("timeline-state-mode", "value"),
        Input("timeline-state-reverse", "checked"),
    )
    def update_timeline_state(mode, reverse):
        return mode, reverse, f"mode={mode!r}\nreverse={reverse!r}"
