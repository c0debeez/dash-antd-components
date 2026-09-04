"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac

PRODUCT_ITEMS = [
    {"key": "1", "label": "产品", "children": "云数据库"},
    {"key": "2", "label": "付费模式", "children": "预付费"},
    {"key": "3", "label": "自动续费", "children": "是"},
    {"key": "4", "label": "下单时间", "children": "2018-04-24 18:00:00"},
    {
        "key": "5",
        "label": "使用时间",
        "children": "2019-04-24 18:00:00",
        "span": 2,
    },
    {
        "key": "6",
        "label": "状态",
        "children": dac.Badge(status="processing", text="运行中"),
        "span": 3,
    },
    {"key": "7", "label": "合同金额", "children": "¥80.00"},
    {"key": "8", "label": "优惠金额", "children": "¥20.00"},
    {"key": "9", "label": "官方票据", "children": "¥60.00"},
    {
        "key": "10",
        "label": "配置信息",
        "children": html.Div(
            [
                "数据盘类型：MongoDB",
                html.Br(),
                "数据库版本：3.4",
                html.Br(),
                "套餐：dds.mongo.mid",
                html.Br(),
                "存储空间：10 GB",
                html.Br(),
                "副本集：3",
                html.Br(),
                "地域：华东 1",
            ]
        ),
    },
]

SIZE_ITEMS = [
    {"key": "1", "label": "产品", "children": "云数据库"},
    {"key": "2", "label": "付费", "children": "预付费"},
    {"key": "3", "label": "时间", "children": "18:00:00"},
    {"key": "4", "label": "金额", "children": "¥80.00"},
    {"key": "5", "label": "优惠", "children": "¥20.00"},
    {"key": "6", "label": "票据", "children": "¥60.00"},
]


def bordered():
    return dac.Descriptions(title="用户信息", bordered=True, items=PRODUCT_ITEMS)


def size():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="descriptions-size-control",
                options=[
                    {"label": "large", "value": "large"},
                    {"label": "medium", "value": "medium"},
                    {"label": "small", "value": "small"},
                ],
                value="large",
                optionType="button",
                buttonStyle="solid",
                style={"width": "fit-content"},
            ),
            dac.Descriptions(
                id="descriptions-size-bordered",
                title="自定义尺寸",
                bordered=True,
                size="large",
                extra=dac.Button("编辑", type="primary"),
                items=SIZE_ITEMS,
            ),
            dac.Descriptions(
                id="descriptions-size-plain",
                title="自定义尺寸",
                size="large",
                extra=dac.Button("编辑", type="primary"),
                items=SIZE_ITEMS,
            ),
        ],
        vertical=True,
        gap="large",
    )


def register_callbacks(app):
    @app.callback(
        Output("descriptions-size-bordered", "size"),
        Output("descriptions-size-plain", "size"),
        Input("descriptions-size-control", "value"),
    )
    def update_descriptions_size(size):
        return size, size

    @app.callback(
        Output("descriptions-item-styles", "bordered"),
        Output("descriptions-item-styles", "layout"),
        Output("descriptions-root-styles", "bordered"),
        Output("descriptions-root-styles", "layout"),
        Input("descriptions-border-control", "checked"),
        Input("descriptions-layout-control", "value"),
    )
    def update_descriptions_style(bordered, layout):
        return bordered, layout, bordered, layout
