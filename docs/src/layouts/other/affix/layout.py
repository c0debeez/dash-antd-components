from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac

from ...spec import DemoSpec


def basic():
    return html.Div(
        [
            dac.Affix(
                dac.Button("增加顶部偏移", id="affix-basic-top-button", type="primary"),
                id="affix-basic-top",
                target="#content-scroll",  # Use your own selector or omit target for window scrolling.
                offsetTop=100,
            ),
            html.Div(style={"height": 180}),
            dac.Affix(
                dac.Button("增加底部偏移", id="affix-basic-bottom-button", type="primary"),
                id="affix-basic-bottom",
                target="#content-scroll",
                offsetBottom=100,
            ),
        ],
        style={"minHeight": 360},
    )


def change_callback():
    return dac.Flex(
        [
            dac.Affix(
                dac.Button("距顶部 120px 固定", type="primary"),
                id="affix-change-observer",
                target="#content-scroll",  # Omit target if the window itself scrolls.
                offsetTop=120,
                affixed=False,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "affixed=False",
                            id="affix-change-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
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
                target="#content-scroll",  # Omit target if the window itself scrolls.
                offsetTop=40,
                affixed=False,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "offsetTop=40\naffixed=False",
                            id="affix-offset-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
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


def register_basic_offsets(app):
    for edge in ("top", "bottom"):
        app.callback(
            Output(f"affix-basic-{edge}", f"offset{edge.title()}"),
            Input(f"affix-basic-{edge}-button", "n_clicks"),
        )(increase_basic_offset)


def increase_basic_offset(clicks):
    return 100 + (clicks or 0) * 10


CHANGE_CALLBACK = """@app.callback(
    Output("affix-change-output", "code"),
    Input("affix-change-observer", "affixed"),
)
def show_affix_change(affixed):
    return f"affixed={bool(affixed)}"
"""

OFFSET_CALLBACK = """@app.callback(
    Output("affix-offset", "offsetTop"),
    Output("affix-offset-output", "code"),
    Input("affix-offset-control", "value"),
    Input("affix-offset", "affixed"),
)
def update_affix_offset(offset, affixed):
    offset = offset if offset is not None else 40
    return offset, f"offsetTop={offset}\\naffixed={bool(affixed)}"
"""


DEMOS = (
    DemoSpec(
        "affix-basic",
        "affix",
        "基本",
        "跟随文档主滚动区，点击按钮分别增大顶部和底部偏移",
        basic,
        python_callback="register_basic_offsets(app)",
        python_callback_dependencies=("register_basic_offsets",),
    ),
    DemoSpec(
        "affix-change",
        "affix",
        "固定状态改变的回调",
        "滚动文档主内容，通过 affixed 获取当前固定状态",
        change_callback,
        python_callback=CHANGE_CALLBACK,
    ),
    DemoSpec(
        "affix-container",
        "affix",
        "滚动容器",
        "使用 CSS 选择器 target 监听指定的垂直滚动容器",
        scroll_container,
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
