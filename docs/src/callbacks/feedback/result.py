"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

import dash_antd_components as dac

from ...utils.i18n import localize_component


def success():
    return dac.Result(
        status="success",
        title="成功购买云服务器 ECS！",
        subTitle="订单号：2017182818828182881。云服务器配置需要 1-5 分钟，请耐心等待。",
        extra=[
            dac.Button("进入控制台", type="primary"),
            dac.Button("再次购买"),
        ],
    )


def register_callbacks(app):
    @app.callback(
        Output("result-semantic-controlled", "status"),
        Output("result-semantic-controlled", "title"),
        Input("result-semantic-toggle", "n_clicks"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def toggle_result_status(n_clicks, locale):
        success = n_clicks % 2 == 1
        status, title = ("success", "操作成功") if success else ("info", "等待下一步操作")
        return status, localize_component(title, locale)
