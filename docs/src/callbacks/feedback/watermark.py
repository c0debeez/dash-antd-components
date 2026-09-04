"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, ctx


def register_callbacks(app):
    @app.callback(
        Output("watermark-config-preview", "content"),
        Output("watermark-config-preview", "rotate"),
        Output("watermark-config-preview", "gap"),
        inputs={
            "content": Input("watermark-config-content", "value"),
            "rotate": Input("watermark-config-rotate", "value"),
            "gap": Input("watermark-config-gap", "value"),
        },
    )
    def configure_watermark(content, rotate, gap):
        distance = gap if gap is not None else 100
        return content or "Ant Design", rotate if rotate is not None else -22, [distance, distance]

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
