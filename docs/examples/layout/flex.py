from __future__ import annotations

from typing import Literal

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec

BASIC_CALLBACK = """app.clientside_callback(
    "function (value) { return value === 'vertical'; }",
    Output("flex-basic-preview", "vertical"),
    Input("flex-basic-orientation", "value"),
)"""

ALIGN_CALLBACK = """app.clientside_callback(
    "function (justify, align) { return [justify, align]; }",
    Output("flex-align-preview", "justify"),
    Output("flex-align-preview", "align"),
    Input("flex-align-justify", "value"),
    Input("flex-align-items", "value"),
)"""

GAP_CALLBACK = '''app.clientside_callback(
    """function (size, customSize) {
        return [
            size === "customize" ? customSize : size,
            size === "customize" ? {} : { display: "none" }
        ];
    }""",
    Output("flex-gap-preview", "gap"),
    Output("flex-gap-slider", "style"),
    Input("flex-gap-size", "value"),
    Input("flex-gap-slider", "value"),
)'''


def basic():
    base_style = {"width": "25%", "height": 54}
    return dac.Flex(
        [
            dac.RadioGroup(
                id="flex-basic-orientation",
                value="horizontal",
                options=["horizontal", "vertical"],
            ),
            dac.Flex(
                [
                    html.Div(
                        style={
                            **base_style,
                            "backgroundColor": "#1677ff" if index % 2 else "#1677ffbf",
                        }
                    )
                    for index in range(4)
                ],
                id="flex-basic-preview",
            ),
        ],
        gap="medium",
        vertical=True,
    )


def align():
    justify_options: list[
        Literal["flex-start", "center", "flex-end", "space-between", "space-around", "space-evenly"]
    ] = [
        "flex-start",
        "center",
        "flex-end",
        "space-between",
        "space-around",
        "space-evenly",
    ]
    align_options: list[Literal["flex-start", "center", "flex-end"]] = ["flex-start", "center", "flex-end"]
    return dac.Flex(
        [
            html.P("选择主轴对齐方式："),
            dac.Segmented(id="flex-align-justify", options=justify_options, value=justify_options[0]),
            html.P("选择交叉轴对齐方式："),
            dac.Segmented(id="flex-align-items", options=align_options, value=align_options[0]),
            dac.Flex(
                [dac.Button("Primary", type="primary") for _ in range(4)],
                id="flex-align-preview",
                justify=justify_options[0],
                align=align_options[0],
                style={
                    "width": "100%",
                    "height": 120,
                    "borderRadius": 6,
                    "border": "1px solid #40a9ff",
                },
            ),
        ],
        gap="medium",
        align="start",
        vertical=True,
    )


def gap():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="flex-gap-size",
                value="small",
                options=["small", "medium", "large", "customize"],
            ),
            dac.Slider(id="flex-gap-slider", value=0, min=0, max=100, style={"display": "none"}),
            dac.Flex(
                [
                    dac.Button("Primary", type="primary"),
                    dac.Button("Default"),
                    dac.Button("Dashed", type="dashed"),
                    dac.Button("Link", type="link"),
                ],
                id="flex-gap-preview",
                gap="small",
            ),
        ],
        gap="medium",
        vertical=True,
    )


def wrap():
    return dac.Flex(
        [dac.Button("Button", type="primary") for _ in range(24)],
        wrap=True,
        gap="small",
    )


def combination():
    return dac.Card(
        dac.Flex(
            [
                html.Img(
                    src="https://zos.alipayobjects.com/rmsportal/jkjgkEfvpUPVyRjUImniVslZfWPnJuuZ.png",
                    alt="avatar",
                    draggable="false",
                    style={"display": "block", "width": 273},
                ),
                dac.Flex(
                    [
                        dac.Title(
                            "“antd is an enterprise-class UI design language and React UI library.”",
                            level=3,
                        ),
                        dac.Button(
                            "Get Started",
                            type="primary",
                            href="https://ant.design",
                            target="_blank",
                        ),
                    ],
                    vertical=True,
                    align="flex-end",
                    justify="space-between",
                    style={"padding": 32},
                ),
            ],
            justify="space-between",
        ),
        hoverable=True,
        style={"width": 620, "maxWidth": "100%"},
        styles={"body": {"padding": 0, "overflow": "hidden"}},
    )


DEMOS = (
    DemoSpec(
        "flex-basic",
        "flex",
        "基本布局",
        "通过 vertical 设置主轴方向",
        basic,
        python_callback=BASIC_CALLBACK,
    ),
    DemoSpec(
        "flex-align",
        "flex",
        "对齐方式",
        "设置主轴与交叉轴方向的对齐方式",
        align,
        python_callback=ALIGN_CALLBACK,
    ),
    DemoSpec(
        "flex-gap",
        "flex",
        "设置间隙",
        "使用预设尺寸或数值设置元素间隙",
        gap,
        python_callback=GAP_CALLBACK,
    ),
    DemoSpec("flex-wrap", "flex", "自动换行", "设置 wrap 后元素超出容器时自动换行", wrap),
    DemoSpec("flex-combination", "flex", "组合使用", "组合 Card、图片、排版和按钮构建内容布局", combination),
)


def register_callbacks(app):
    app.clientside_callback(
        "function (value) { return value === 'vertical'; }",
        Output("flex-basic-preview", "vertical"),
        Input("flex-basic-orientation", "value"),
    )
    app.clientside_callback(
        "function (justify, align) { return [justify, align]; }",
        Output("flex-align-preview", "justify"),
        Output("flex-align-preview", "align"),
        Input("flex-align-justify", "value"),
        Input("flex-align-items", "value"),
    )
    app.clientside_callback(
        """function (size, customSize) {
            return [
                size === "customize" ? customSize : size,
                size === "customize" ? {} : { display: "none" }
            ];
        }""",
        Output("flex-gap-preview", "gap"),
        Output("flex-gap-slider", "style"),
        Input("flex-gap-size", "value"),
        Input("flex-gap-slider", "value"),
    )
