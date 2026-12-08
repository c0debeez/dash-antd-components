"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, ctx


def register_callbacks(app):
    @app.callback(
        Output("watermark-config-preview", "content"),
        Output("watermark-config-preview", "rotate"),
        Output("watermark-config-preview", "gap"),
        Output("watermark-config-preview", "font"),
        Output("watermark-config-preview", "zIndex"),
        Output("watermark-config-preview", "offset"),
        Input("watermark-config-content", "value"),
        Input("watermark-config-rotate", "value"),
        Input("watermark-config-gap-x", "value"),
        Input("watermark-config-gap-y", "value"),
        Input("watermark-config-color", "value"),
        Input("watermark-config-font-size", "value"),
        Input("watermark-config-z-index", "value"),
        Input("watermark-config-offset-x", "value"),
        Input("watermark-config-offset-y", "value"),
    )
    def configure_watermark(content, rotate, gap_x, gap_y, color, font_size, z_index, offset_x, offset_y):
        gap = [100 if gap_x is None else gap_x, 100 if gap_y is None else gap_y]
        offset = (
            None
            if offset_x is None and offset_y is None
            else [gap[0] / 2 if offset_x is None else offset_x, gap[1] / 2 if offset_y is None else offset_y]
        )
        font = {"color": color or "rgba(0, 0, 0, 0.15)", "fontSize": font_size or 16}
        return (
            content or "Ant Design",
            rotate if rotate is not None else -22,
            gap,
            font,
            (11 if z_index is None else z_index),
            offset,
        )

    @app.callback(
        Output("watermark-modal", "open"),
        prevent_initial_call=True,
        inputs={
            "open_clicks": Input("watermark-modal-open", "n_clicks"),
            "confirms": Input("watermark-modal", "n_confirm"),
            "cancels": Input("watermark-modal", "n_cancel"),
        },
    )
    def toggle_watermark_modal(**_):
        return ctx.triggered_id == "watermark-modal-open"

    @app.callback(
        Output("watermark-drawer", "open"),
        Input("watermark-drawer-open", "n_clicks"),
        Input("watermark-drawer", "n_close"),
        prevent_initial_call=True,
    )
    def toggle_watermark_drawer(open_clicks, closes):
        return ctx.triggered_id == "watermark-drawer-open"

    @app.callback(
        Output("watermark-plain-drawer", "open"),
        Input("watermark-plain-drawer-open", "n_clicks"),
        Input("watermark-plain-drawer", "n_close"),
        prevent_initial_call=True,
    )
    def toggle_plain_drawer(open_clicks, closes):
        return ctx.triggered_id == "watermark-plain-drawer-open"

    @app.callback(Output("watermark-state-output", "code"), Input("watermark-state", "n_remove"))
    def show_watermark_state(n_remove):
        return f"n_remove={n_remove or 0}"
