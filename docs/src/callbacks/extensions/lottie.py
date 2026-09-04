"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, ctx, no_update


def register_callbacks(app):
    @app.callback(
        Output("lottie-basic-animation", "src"),
        Input("lottie-basic-selector", "value"),
    )
    def switch_lottie_source(src):
        return src

    @app.callback(
        Output("lottie-control", "operation"),
        prevent_initial_call=True,
        inputs={
            "_": Input("lottie-play", "n_clicks"),
            "__": Input("lottie-pause", "n_clicks"),
            "___": Input("lottie-stop", "n_clicks"),
            "____": Input("lottie-reload", "n_clicks"),
        },
    )
    def control_lottie(_, __, ___, ____):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, str):
            return no_update
        return {
            "lottie-play": "play",
            "lottie-pause": "pause",
            "lottie-stop": "stop",
            "lottie-reload": "reload",
        }[triggered_id]

    @app.callback(
        Output("lottie-output", "code"),
        inputs={
            "status": Input("lottie-control", "status"),
            "ready": Input("lottie-control", "ready"),
            "completes": Input("lottie-control", "n_complete"),
            "loops": Input("lottie-control", "n_loop_complete"),
        },
    )
    def show_lottie_state(status, ready, completes, loops):
        return f"status={status}\nready={ready}\nn_complete={completes or 0}\nn_loop_complete={loops or 0}"
