"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ...utils.i18n import normalize_locale

BASIC_ITEMS = [
    {"title": "已完成", "content": "这是内容"},
    {"title": "进行中", "content": "这是内容", "subTitle": "剩余 00:00:08"},
    {"title": "等待中", "content": "这是内容"},
]


def vertical():
    return dac.Flex(
        [
            html.Div(dac.Steps(orientation="vertical", current=1, items=BASIC_ITEMS), style={"flex": 1}),
            html.Div(
                dac.Steps(orientation="vertical", current=1, items=BASIC_ITEMS, size="small"),
                style={"flex": 1},
            ),
        ],
        gap="medium",
        wrap="wrap",
    )


def register_callbacks(app):
    @app.callback(
        Output("steps-max-count-steps", "items"),
        Output("steps-max-count-steps", "current"),
        Output("steps-max-count-prev", "disabled"),
        Output("steps-max-count-next", "disabled"),
        inputs={
            "count": Input("steps-max-count-input", "value"),
            "_prev_clicks": Input("steps-max-count-prev", "n_clicks"),
            "_next_clicks": Input("steps-max-count-next", "n_clicks"),
            "current": State("steps-max-count-steps", "current"),
            "locale": State("locale", "data"),
        },
    )
    def update_max_count(count, _prev_clicks, _next_clicks, current, locale):
        count = int(count or 3)
        if ctx.triggered_id == "steps-max-count-prev":
            current = max((current or 0) - 1, 0)
        elif ctx.triggered_id == "steps-max-count-next":
            current = min((current or 0) + 1, count - 1)
        else:
            current = (count - 1) // 2

        english = normalize_locale(locale) == "en-us"
        items = [{"title": f"Step {index}" if english else f"步骤 {index}"} for index in range(1, count + 1)]
        return items, current, current <= 0, current >= count - 1

    @app.callback(
        Output("steps-clickable-horizontal", "current"),
        Output("steps-clickable-vertical", "current"),
        Input("steps-clickable-horizontal", "current"),
        Input("steps-clickable-vertical", "current"),
        prevent_initial_call=True,
    )
    def sync_clickable_steps(horizontal, vertical):
        current = horizontal if ctx.triggered_id == "steps-clickable-horizontal" else vertical
        return current, current

    @app.callback(
        Output("steps-panel-filled", "current"),
        Output("steps-panel-outlined", "current"),
        Input("steps-panel-filled", "current"),
        Input("steps-panel-outlined", "current"),
        prevent_initial_call=True,
    )
    def sync_panel_steps(filled, outlined):
        current = filled if ctx.triggered_id == "steps-panel-filled" else outlined
        return current, current

    @app.callback(
        Output("steps-navigation-small", "current"),
        Output("steps-navigation-default", "current"),
        Output("steps-navigation-disabled", "current"),
        prevent_initial_call=True,
        inputs={
            "small": Input("steps-navigation-small", "current"),
            "default": Input("steps-navigation-default", "current"),
            "disabled": Input("steps-navigation-disabled", "current"),
        },
    )
    def sync_navigation_steps(small, default, disabled):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, str):
            return no_update, no_update, no_update
        current = {
            "steps-navigation-small": small,
            "steps-navigation-default": default,
            "steps-navigation-disabled": disabled,
        }[triggered_id]
        return current, current, current

    @app.callback(
        Output("steps-state-output", "children"),
        Input("steps-state-demo", "current"),
    )
    def show_steps_state(current):
        return f"current={current}"
