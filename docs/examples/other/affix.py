from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return html.Div(
        [
            dac.Affix(
                dac.Button("固定在顶部", type="primary"),
                offsetTop=20,
            ),
            html.Div(style={"height": 180}),
            dac.Affix(
                dac.Button("固定在底部"),
                offsetBottom=20,
            ),
        ],
        style={"minHeight": 360},
    )


def change_callback():
    return dac.Flex(
        [
            dac.Affix(
                dac.Button("距顶部 120px 固定", type="primary"),
                id="affix-change",
                offsetTop=120,
                affixed=False,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "affixed=False\nn_changes=0",
                            id="affix-change-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                            theme="system",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
        style={"minHeight": 240},
    )


def scroll_container():
    return html.Div(
        [
            html.Div(
                [
                    dac.Affix(
                        dac.Button("固定在容器顶部", type="primary"),
                        target="#affix-scroll-container",
                        offsetTop=0,
                    ),
                    html.Div(
                        [dac.Paragraph(f"滚动容器内容 {index + 1}") for index in range(10)],
                        style={"paddingTop": 16},
                    ),
                ],
                id="affix-scroll-container",
                style={
                    "height": 220,
                    "overflowY": "auto",
                    "padding": 16,
                    "border": "1px solid var(--ant-color-border)",
                    "borderRadius": "var(--ant-border-radius)",
                    "background": "var(--ant-color-bg-container)",
                },
            )
        ]
    )


def dynamic_offset():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Text("顶部偏移"),
                    dac.Slider(
                        id="affix-offset-control",
                        min=0,
                        max=160,
                        value=40,
                        className="min-w-56 flex-1",
                    ),
                ],
                gap="medium",
                align="center",
                className="w-full max-w-xl",
            ),
            dac.Affix(
                dac.Button("动态偏移固钉", type="primary"),
                id="affix-offset",
                offsetTop=40,
                affixed=False,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "offsetTop=40\naffixed=False\nn_changes=0",
                            id="affix-offset-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                            theme="system",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
        style={"minHeight": 260},
    )


CHANGE_CALLBACK = """@app.callback(
    Output("affix-change-output", "code"),
    Input("affix-change", "affixed"),
    Input("affix-change", "value"),
)
def show_affix_change(affixed, value):
    return f"affixed={bool(affixed)}\\nn_changes={value or 0}"
"""

OFFSET_CALLBACK = """@app.callback(
    Output("affix-offset", "offsetTop"),
    Output("affix-offset-output", "code"),
    Input("affix-offset-control", "value"),
    Input("affix-offset", "affixed"),
    Input("affix-offset", "value"),
)
def update_affix_offset(offset, affixed, value):
    offset = offset if offset is not None else 40
    return offset, (
        f"offsetTop={offset}\\n"
        f"affixed={bool(affixed)}\\n"
        f"value={value or 0}"
    )
"""


DEMOS = (
    DemoSpec("affix-basic", "affix", "基本", "将按钮固定在窗口顶部或底部", basic),
    DemoSpec(
        "affix-change",
        "affix",
        "固定状态改变的回调",
        "通过 affixed 和 value 获取当前固定状态及变化次数",
        change_callback,
        python_callback=CHANGE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "affix-container",
        "affix",
        "滚动容器",
        "使用 CSS 选择器 target 监听指定的垂直滚动容器",
        scroll_container,
        wide=True,
    ),
    DemoSpec(
        "affix-dynamic-offset",
        "affix",
        "动态偏移",
        "使用 Dash 回调调整 offsetTop 并同步固定状态",
        dynamic_offset,
        python_callback=OFFSET_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("affix-change-output", "code"),
        Input("affix-change", "affixed"),
        Input("affix-change", "affixed"),
    )
    def show_affix_change(affixed, value):
        return f"affixed={bool(affixed)}\nn_changes={value or 0}"

    @app.callback(
        Output("affix-offset", "offsetTop"),
        Output("affix-offset-output", "code"),
        inputs={
            "offset": Input("affix-offset-control", "value"),
            "affixed": Input("affix-offset", "affixed"),
            "value": Input("affix-offset", "affixed"),
        },
    )
    def update_affix_offset(offset, affixed, value):
        offset = offset if offset is not None else 40
        return offset, (f"offsetTop={offset}\naffixed={bool(affixed)}\nn_changes={value or 0}")
