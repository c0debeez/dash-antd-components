"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, ctx, no_update

import dash_antd_components as dac

from ...layouts.data_display.image.layout import PHOTO_URL


def register_callbacks(app):
    @app.callback(
        Output("image-generate-timer", "disabled"),
        Output("image-generate-timer", "n_intervals"),
        Output("image-generate-progress", "percent"),
        Output("image-generate-result", "children"),
        Output("image-generate-button", "disabled"),
        Input("image-generate-button", "n_clicks"),
        Input("image-generate-timer", "n_intervals"),
        prevent_initial_call=True,
    )
    def generate_image(_clicks, tick):
        if ctx.triggered_id == "image-generate-button":
            return False, 0, 0, None, True
        percent = min(100, tick * 10)
        if percent < 100:
            return False, no_update, percent, no_update, True
        return True, no_update, 100, dac.Image(width=200, src=PHOTO_URL), False

    for level in ("outer", "inner"):

        @app.callback(
            Output(f"image-nested-{level}", "open"),
            Input(f"image-nested-open-{level}", "n_clicks"),
            prevent_initial_call=True,
        )
        def open_nested_modal(_):
            return True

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
