"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac


def customize():
    return dac.Empty(
        image="https://gw.alipayobjects.com/zos/antfincdn/ZHrcdLPrvN/empty.svg",
        styles={"image": {"height": 60}},
        description=dac.Text(
            [
                "自定义",
                dac.Link("描述", href="#api"),
            ]
        ),
        children=dac.Button("立即创建", type="primary"),
    )


def register_callbacks(app):
    @app.callback(
        Output("empty-global-config-provider", "renderEmpty"),
        Input("empty-global-config-switch", "checked"),
    )
    def toggle_global_empty(customize):
        if not customize:
            return None
        return html.Div(
            [
                dac.Icon(icon="smile-outlined", style={"fontSize": 20}),
                dac.Paragraph("Data Not Found"),
            ],
            style={"textAlign": "center"},
        )
