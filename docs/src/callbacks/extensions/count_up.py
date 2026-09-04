"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, ctx, no_update


def register_callbacks(app):
    @app.callback(
        Output("count-up-control", "operation"),
        prevent_initial_call=True,
        inputs={
            "_": Input("count-up-start", "n_clicks"),
            "__": Input("count-up-pause", "n_clicks"),
            "___": Input("count-up-reset", "n_clicks"),
        },
    )
    def control_count_up(_, __, ___):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, str):
            return no_update
        return {
            "count-up-start": "start",
            "count-up-pause": "pauseResume",
            "count-up-reset": "reset",
        }[triggered_id]

    @app.callback(
        Output("count-up-output", "code"),
        inputs={
            "starts": Input("count-up-control", "n_start"),
            "ends": Input("count-up-control", "n_end"),
            "pauses": Input("count-up-control", "n_pause_resume"),
            "resets": Input("count-up-control", "n_reset"),
        },
    )
    def show_count_up_state(starts, ends, pauses, resets):
        return f"n_start={starts or 0}\nn_end={ends or 0}\nn_pause_resume={pauses or 0}\nn_reset={resets or 0}"
