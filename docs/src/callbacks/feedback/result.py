"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output

import dash_antd_components as dac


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
        prevent_initial_call=True,
    )
    def toggle_result_status(n_clicks):
        success = n_clicks % 2 == 1
        return ("success", "操作成功") if success else ("info", "等待下一步操作")
