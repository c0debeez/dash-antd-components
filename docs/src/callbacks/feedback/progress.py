"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State, ctx


def register_callbacks(app):
    @app.callback(
        Output("progress-dynamic-line", "percent"),
        Output("progress-dynamic-line", "status"),
        Output("progress-dynamic-circle", "percent"),
        Output("progress-dynamic-circle", "status"),
        Output("progress-dynamic-state", "children"),
        prevent_initial_call=True,
        inputs={
            "_": Input("progress-dynamic-minus", "n_clicks"),
            "__": Input("progress-dynamic-plus", "n_clicks"),
            "percent": State("progress-dynamic-line", "percent"),
        },
    )
    def update_progress(_, __, percent):
        step = 10 if ctx.triggered_id == "progress-dynamic-plus" else -10
        next_percent = max(0, min(100, (percent or 0) + step))
        status = "success" if next_percent == 100 else "normal"
        state = f"percent={next_percent}, status={status}"
        return next_percent, status, next_percent, status, state
