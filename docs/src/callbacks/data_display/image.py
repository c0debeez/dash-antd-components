"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(
        Output("image-gallery", "open"),
        Input("image-gallery-open", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_image_gallery(_):
        return True

    @app.callback(
        Output("image-gallery-state", "code"),
        inputs={
            "opened": Input("image-gallery", "open"),
            "current": Input("image-gallery", "current"),
        },
    )
    def show_image_gallery_state(opened, current):
        return f"open={opened}\ncurrent={current}"

    @app.callback(
        Output("image-controlled", "open"),
        Input("image-controlled-button", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_image_preview(_):
        return True

    @app.callback(
        Output("image-state-output", "code"),
        inputs={
            "opened": Input("image-state", "open"),
            "n_load": Input("image-state", "n_load"),
            "n_error": Input("image-state", "n_error"),
        },
    )
    def show_image_state(opened, n_load, n_error):
        return f"open={opened}\nn_load={n_load or 0}\nn_error={n_error or 0}"
