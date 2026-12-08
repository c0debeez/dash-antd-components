"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from secrets import randbelow

from dash import Input, Output, State, ctx, html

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
        Input("badge-decrease", "n_clicks"),
        Input("badge-increase", "n_clicks"),
        Input("badge-random", "n_clicks"),
        State("badge-dynamic-count", "count"),
        prevent_initial_call=True,
    )
    def update_badge_count(_decrease, _increase, _random, count):
        if ctx.triggered_id == "badge-decrease":
            return max(0, count - 1)
        if ctx.triggered_id == "badge-random":
            return randbelow(100)
        return count + 1

    @app.callback(Output("badge-dynamic-dot", "dot"), Input("badge-dot-switch", "checked"))
    def toggle_dynamic_dot(dot):
        return dot

    @app.callback(
        Output("badge-dynamic-output", "code"),
        Input("badge-dynamic-count", "count"),
        Input("badge-dynamic-dot", "dot"),
    )
    def show_dynamic_state(count, dot):
        return f"count={count}\ndot={dot}"
