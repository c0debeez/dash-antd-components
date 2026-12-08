"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import ALL, Input, Output, ctx, no_update

import dash_antd_components as dac


def active():
    return dac.Skeleton(active=True)


def register_callbacks(app):
    @app.callback(
        Output("skeleton-element-button-inline", "active"),
        Output("skeleton-element-avatar", "active"),
        Output("skeleton-element-input-inline", "active"),
        Output("skeleton-element-button-block", "active"),
        Output("skeleton-element-input-block", "active"),
        Output("skeleton-element-image", "active"),
        Output("skeleton-element-node-empty", "active"),
        Output("skeleton-element-node-custom", "active"),
        Output("skeleton-element-button-inline", "size"),
        Output("skeleton-element-avatar", "size"),
        Output("skeleton-element-input-inline", "size"),
        Output("skeleton-element-button-block", "size"),
        Output("skeleton-element-input-block", "size"),
        Output("skeleton-element-button-inline", "shape"),
        Output("skeleton-element-button-block", "shape"),
        Output("skeleton-element-avatar", "shape"),
        Output("skeleton-element-button-block", "block"),
        Output("skeleton-element-input-block", "block"),
        inputs={
            "active": Input("skeleton-element-active", "checked"),
            "block": Input("skeleton-element-block", "checked"),
            "size": Input("skeleton-element-size", "value"),
            "button_shape": Input("skeleton-element-button-shape", "value"),
            "avatar_shape": Input("skeleton-element-avatar-shape", "value"),
        },
    )
    def configure_skeleton_elements(active, block, size, button_shape, avatar_shape):
        return (
            *([active] * 8),
            *([size] * 5),
            button_shape,
            button_shape,
            avatar_shape,
            block,
            block,
        )

    @app.callback(
        Output("skeleton-children-content", "loading"),
        Output("skeleton-children-toggle", "disabled"),
        Output("skeleton-children-timer", "disabled"),
        Output("skeleton-children-timer", "n_intervals"),
        Input("skeleton-children-toggle", "n_clicks"),
        Input("skeleton-children-timer", "n_intervals"),
        prevent_initial_call=True,
    )
    def toggle_skeleton_content(_, ticks):
        if ctx.triggered_id == "skeleton-children-toggle":
            return True, True, False, 0
        if ticks:
            return False, False, True, no_update
        return (no_update,) * 4

    @app.callback(
        Output({"type": "skeleton-list-item", "index": ALL}, "loading"),
        Input("skeleton-list-switch", "checked"),
    )
    def toggle_skeleton_list(show_content):
        return [not show_content] * 3
