"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ...layouts.feedback.spin.layout import PROGRESS_JS
from ...utils.i18n import localize_component


def alert():
    return dac.Alert(
        title="提示消息标题",
        description="关于此提示消息的进一步说明。",
        type="info",
    )


def description():
    content = html.Div(
        style={
            "height": 120,
            "padding": 50,
            "background": "var(--ant-color-fill-tertiary)",
            "borderRadius": "var(--ant-border-radius)",
        }
    )
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Spin(content, description="加载中", size="small"),
                    dac.Spin(content, description="加载中"),
                    dac.Spin(content, description="加载中", size="large"),
                ],
                gap="medium",
                wrap=True,
            ),
            dac.Spin(alert(), description="加载中..."),
        ],
        vertical=True,
        gap="medium",
    )


def register_callbacks(app):
    @app.callback(Output("spin-nested", "spinning"), Input("spin-nested-switch", "checked"))
    def toggle_nested_spin(spinning):
        return spinning

    @app.callback(Output("spin-delay", "spinning"), Input("spin-delay-switch", "checked"))
    def toggle_delayed_spin(spinning):
        return spinning

    app.clientside_callback(
        PROGRESS_JS,
        Output("spin-progress-small", "percent"),
        Output("spin-progress-medium", "percent"),
        Output("spin-progress-large", "percent"),
        Output("spin-progress-timer", "disabled"),
        Output("spin-progress-timer", "n_intervals"),
        Input("spin-progress-auto", "checked"),
        Input("spin-progress-timer", "n_intervals"),
    )

    @app.callback(
        Output("spin-fullscreen", "spinning"),
        Output("spin-fullscreen", "percent"),
        Output("spin-fullscreen-interval", "disabled"),
        Output("spin-fullscreen-start", "data"),
        prevent_initial_call=True,
        inputs={
            "_": Input("spin-fullscreen-show", "n_clicks"),
            "n_intervals": Input("spin-fullscreen-interval", "n_intervals"),
            "start": State("spin-fullscreen-start", "data"),
        },
    )
    def control_fullscreen_spin(_, n_intervals, start):
        if ctx.triggered_id == "spin-fullscreen-show":
            return True, 0, False, n_intervals or 0
        percent = ((n_intervals or 0) - (start or 0)) * 5
        if percent > 120:
            return False, 0, True, no_update
        return True, percent, False, no_update

    @app.callback(
        Output("spin-state", "spinning"),
        Output("spin-state", "percent"),
        Output("spin-state", "description"),
        Output("spin-state-output", "code"),
        Input("spin-state-spinning", "checked"),
        Input("spin-state-percent", "value"),
        State("locale", "data"),
    )
    def update_spin_state(spinning, percent, locale):
        description = f"{percent}%" if spinning else localize_component("已停止", locale)
        state = f"spinning={spinning}\npercent={percent}"
        return spinning, percent, description, state
