"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, ctx, html

import dash_antd_components as dac


def dot():
    return dac.Flex(
        [
            dac.Badge(dac.Icon(icon="notification-outlined", style={"fontSize": 16}), dot=True),
            dac.Badge(html.A("链接内容", href="#"), dot=True),
        ],
        wrap=True,
        gap="large",
        align="center",
    )


def register_callbacks(app):
    @app.callback(
        Output("badge-standalone-warning", "count"),
        Output("badge-standalone-default", "count"),
        Output("badge-standalone-icon", "count"),
        Output("badge-standalone-custom", "count"),
        Input("badge-standalone-switch", "checked"),
    )
    def toggle_standalone_badges(show):
        icon = dac.Icon(icon="clock-circle-outlined", style={"color": "#f5222d"})
        return (11, 25, icon, 109) if show else (0, 0, 0, 0)

    @app.callback(
        Output("badge-dynamic-count", "count"),
        Output("badge-dynamic-dot", "dot"),
        Output("badge-dynamic-output", "code"),
        prevent_initial_call=True,
        inputs={
            "decrease": Input("badge-decrease", "n_clicks"),
            "increase": Input("badge-increase", "n_clicks"),
            "random_clicks": Input("badge-random", "n_clicks"),
            "dot": Input("badge-dot-switch", "checked"),
        },
    )
    def update_badge_count(decrease, increase, random_clicks, dot):
        if ctx.triggered_id == "badge-decrease":
            count = max(0, 5 + (increase or 0) - (decrease or 0))
        elif ctx.triggered_id == "badge-random":
            count = (random_clicks * 37) % 100
        else:
            count = 5 + (increase or 0) - (decrease or 0)
        return count, dot, f"count={count}\ndot={dot}"
