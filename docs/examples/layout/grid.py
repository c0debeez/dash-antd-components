from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec

PLAYGROUND_CALLBACK = """@app.callback(
    Output("grid-playground-row", "children"),
    Output("grid-playground-row", "gutter"),
    Output("grid-playground-another-row", "children"),
    Output("grid-playground-another-row", "gutter"),
    Output("grid-playground-horizontal-value", "children"),
    Output("grid-playground-vertical-value", "children"),
    Output("grid-playground-code", "code"),
    Output("grid-playground-another-code", "code"),
    Input("grid-playground-horizontal", "value"),
    Input("grid-playground-vertical", "value"),
    Input("grid-playground-count", "value"),
    Input("usage-preferences", "data"),
)
def update_grid(horizontal_index, vertical_index, count_index, preferences):
    gutters = [8, 16, 24, 32, 40, 48]
    counts = [2, 3, 4, 6, 8, 12]
    horizontal = gutters[horizontal_index]
    vertical = gutters[vertical_index]
    count = counts[count_index]
    span = 24 // count
    gutter = [horizontal, vertical]
    column_text = "Column" if (preferences or {}).get("locale") == "en-us" else "列"
    col_style = {
        "border": 0,
        "paddingBlock": 0,
        "backgroundColor": "transparent",
    }
    box_style = {
        "height": 120,
        "lineHeight": "120px",
        "textAlign": "center",
        "color": "#fff",
        "backgroundColor": "#0092ff",
        "borderRadius": 4,
    }

    def columns(prefix, repeats=1):
        return [
            dac.Col(
                html.Div(column_text, style=box_style),
                span=span,
                style=col_style,
            )
            for index in range(count * repeats)
        ]

    def code(repeats=1):
        col_code = "\\n".join(f"        dac.Col(span={span})," for _ in range(count * repeats))
        return f"dac.Row(\\n    [\\n{col_code}\\n    ],\\n    gutter={gutter},\\n)"

    return (
        columns("row", 2),
        gutter,
        columns("another"),
        gutter,
        horizontal,
        vertical,
        code(2),
        code(),
    )"""

BREAKPOINT_CALLBACK = """@app.callback(
    Output("grid-breakpoint-output", "children"),
    Input("grid-breakpoint-state", "activeBreakpoints"),
)
def show_breakpoints(active_breakpoints):
    active = set(active_breakpoints or [])
    return [
        dac.Tag(name, color="blue" if name in active else "default")
        for name in ("xs", "sm", "md", "lg", "xl", "xxl", "xxxl")
    ]"""


def basic():
    cell_style = {"background": "#1677ff", "color": "#fff", "padding": "16px 0", "textAlign": "center"}
    alt_cell_style = {**cell_style, "background": "#4096ff"}
    row_style = {"marginBottom": 16}
    return html.Div(
        [
            dac.Row(
                [
                    dac.Col(html.Div("col-24", style=cell_style), span=24),
                ],
                style=row_style,
            ),
            dac.Row(
                [
                    dac.Col(html.Div("col-12", style=cell_style), span=12),
                    dac.Col(html.Div("col-12", style=alt_cell_style), span=12),
                ],
                style=row_style,
            ),
            dac.Row(
                [
                    dac.Col(html.Div("col-8", style=cell_style), span=8),
                    dac.Col(html.Div("col-8", style=alt_cell_style), span=8),
                    dac.Col(html.Div("col-8", style=cell_style), span=8),
                ],
                style=row_style,
            ),
            dac.Row(
                [
                    dac.Col(html.Div("col-6", style=cell_style), span=6),
                    dac.Col(html.Div("col-6", style=alt_cell_style), span=6),
                    dac.Col(html.Div("col-6", style=cell_style), span=6),
                    dac.Col(html.Div("col-6", style=alt_cell_style), span=6),
                ]
            ),
        ]
    )


def gutter():
    style = {"padding": "8px 0", "backgroundColor": "#0092ff", "textAlign": "center"}
    return html.Div(
        [
            dac.Divider("水平间隔", titlePlacement="start"),
            dac.Row(
                [dac.Col(html.Div("col-6", style=style), className="gutter-row", span=6) for _ in range(4)],
                gutter=16,
            ),
            dac.Divider("响应式间隔", titlePlacement="start"),
            dac.Row(
                [dac.Col(html.Div("col-6", style=style), className="gutter-row", span=6) for _ in range(4)],
                gutter={"xs": 8, "sm": 16, "md": 24, "lg": 32},
            ),
            dac.Divider("垂直间隔", titlePlacement="start"),
            dac.Row(
                [dac.Col(html.Div("col-6", style=style), className="gutter-row", span=6) for _ in range(8)],
                gutter=[16, 24],
            ),
            dac.Divider("字符串间隔", titlePlacement="start"),
            dac.Row(
                [dac.Col(html.Div("col-6", style=style), className="gutter-row", span=6) for _ in range(4)],
                gutter="2rem",
            ),
        ]
    )


def offset():
    cell_style = {"background": "#1677ff", "color": "#fff", "padding": "16px 0", "textAlign": "center"}
    alt_cell_style = {**cell_style, "background": "#4096ff"}
    row_style = {"marginBottom": 16}
    return html.Div(
        [
            dac.Row(
                [
                    dac.Col(html.Div("col-8", style=cell_style), span=8),
                    dac.Col(html.Div("col-8 col-offset-8", style=alt_cell_style), span=8, offset=8),
                ],
                style=row_style,
            ),
            dac.Row(
                [
                    dac.Col(html.Div("col-6 col-offset-6", style=cell_style), span=6, offset=6),
                    dac.Col(html.Div("col-6 col-offset-6", style=alt_cell_style), span=6, offset=6),
                ],
                style=row_style,
            ),
            dac.Row(dac.Col(html.Div("col-12 col-offset-6", style=cell_style), span=12, offset=6)),
        ]
    )


def sort():
    cell_style = {"background": "#1677ff", "color": "#fff", "padding": "16px 0", "textAlign": "center"}
    alt_cell_style = {**cell_style, "background": "#4096ff"}
    return dac.Row(
        [
            dac.Col(html.Div("col-18 col-push-6", style=cell_style), span=18, push=6),
            dac.Col(html.Div("col-6 col-pull-18", style=alt_cell_style), span=6, pull=18),
        ]
    )


def flex():
    row_style = {"backgroundColor": "rgba(128, 128, 128, 0.08)"}
    column_style = {
        "padding": "16px 0",
        "backgroundColor": "#1677ff",
        "color": "#fff",
        "textAlign": "center",
    }
    return html.Div(
        [
            dac.Divider("子元素左对齐", titlePlacement="start"),
            dac.Row(
                [dac.Col("col-4", span=4, style=column_style) for _ in range(4)],
                justify="start",
                style=row_style,
            ),
            dac.Divider("子元素居中对齐", titlePlacement="start"),
            dac.Row(
                [dac.Col("col-4", span=4, style=column_style) for _ in range(4)],
                justify="center",
                style=row_style,
            ),
            dac.Divider("子元素右对齐", titlePlacement="start"),
            dac.Row(
                [dac.Col("col-4", span=4, style=column_style) for _ in range(4)],
                justify="end",
                style=row_style,
            ),
            dac.Divider("子元素两端对齐", titlePlacement="start"),
            dac.Row(
                [dac.Col("col-4", span=4, style=column_style) for _ in range(4)],
                justify="space-between",
                style=row_style,
            ),
            dac.Divider("子元素环绕对齐", titlePlacement="start"),
            dac.Row(
                [dac.Col("col-4", span=4, style=column_style) for _ in range(4)],
                justify="space-around",
                style=row_style,
            ),
            dac.Divider("子元素均匀对齐", titlePlacement="start"),
            dac.Row(
                [dac.Col("col-4", span=4, style=column_style) for _ in range(4)],
                justify="space-evenly",
                style=row_style,
            ),
        ]
    )


def flex_align():
    row_style = {
        "backgroundColor": "rgba(128, 128, 128, 0.08)",
        "minHeight": 120,
    }
    box_style = {
        "background": "#1677ff",
        "color": "#fff",
        "display": "flex",
        "alignItems": "center",
        "justifyContent": "center",
        "margin": 0,
    }
    heights = [100, 50, 120, 80]

    def demo_row(align, justify):
        return dac.Row(
            [
                dac.Col(
                    html.P("col-4", style={**box_style, "height": height}),
                    span=4,
                )
                for height in heights
            ],
            justify=justify,
            align=align,
            style=row_style,
        )

    return html.Div(
        [
            dac.Divider("顶部对齐", titlePlacement="start"),
            demo_row("top", "center"),
            dac.Divider("垂直居中", titlePlacement="start"),
            demo_row("middle", "space-around"),
            dac.Divider("底部对齐", titlePlacement="start"),
            demo_row("bottom", "space-between"),
        ]
    )


def flex_order():
    cell_style = {"background": "#1677ff", "color": "#fff", "padding": "16px 0", "textAlign": "center"}
    alt_cell_style = {**cell_style, "background": "#4096ff"}
    row_style = {"marginBottom": 16}
    return html.Div(
        [
            dac.Row(
                [
                    dac.Col(html.Div(f"{order} col-order-{order}", style=cell_style), span=6, order=order)
                    for order in (4, 3, 2, 1)
                ],
                style=row_style,
            ),
            dac.Row(
                [
                    dac.Col(
                        html.Div(f"列 {index + 1}", style=alt_cell_style),
                        span=6,
                        xs={"order": 4 - index},
                        sm={"order": index + 1},
                        md={"order": 4 - index},
                        lg={"order": index + 1},
                    )
                    for index in range(4)
                ]
            ),
        ]
    )


def flex_stretch():
    cell_style = {"background": "#1677ff", "color": "#fff", "padding": "16px 0", "textAlign": "center"}
    alt_cell_style = {**cell_style, "background": "#4096ff"}
    return html.Div(
        [
            dac.Divider("百分比列", titlePlacement="start"),
            dac.Row(
                [
                    dac.Col("2 / 5", flex=2, style=cell_style),
                    dac.Col("3 / 5", flex=3, style=alt_cell_style),
                ]
            ),
            dac.Divider("填充剩余空间", titlePlacement="start"),
            dac.Row(
                [
                    dac.Col("100px", flex="100px", style=cell_style),
                    dac.Col("填充剩余空间", flex="auto", style=alt_cell_style),
                ]
            ),
            dac.Divider("原始 Flex 样式", titlePlacement="start"),
            dac.Row(
                [
                    dac.Col("1 1 200px", flex="1 1 200px", style=cell_style),
                    dac.Col("0 1 300px", flex="0 1 300px", style=alt_cell_style),
                ]
            ),
            dac.Row(
                [
                    dac.Col(
                        html.Div("none", style={"padding": "0 16px"}),
                        flex="none",
                        style=cell_style,
                    ),
                    dac.Col("自动填充且不换行", flex="auto", style=alt_cell_style),
                ],
                wrap=False,
            ),
        ]
    )


def responsive():
    cell_style = {"background": "#1677ff", "color": "#fff", "padding": "16px 0", "textAlign": "center"}
    alt_cell_style = {**cell_style, "background": "#4096ff"}
    return dac.Row(
        [
            dac.Col("Col", xs=2, sm=4, md=6, lg=8, xl=10, style=cell_style),
            dac.Col("Col", xs=20, sm=16, md=12, lg=8, xl=4, style=alt_cell_style),
            dac.Col("Col", xs=2, sm=4, md=6, lg=8, xl=10, style=cell_style),
        ]
    )


def responsive_flex():
    cell_style = {"background": "#1677ff", "color": "#fff", "padding": "16px 0", "textAlign": "center"}
    alt_cell_style = {**cell_style, "background": "#4096ff"}
    return dac.Row(
        [
            dac.Col(
                "Col",
                xs={"flex": "100%"},
                sm={"flex": "50%"},
                md={"flex": "40%"},
                lg={"flex": "20%"},
                xl={"flex": "10%"},
                style=cell_style if index % 2 == 0 else alt_cell_style,
            )
            for index in range(10)
        ]
    )


def responsive_more():
    cell_style = {"background": "#1677ff", "color": "#fff", "padding": "16px 0", "textAlign": "center"}
    alt_cell_style = {**cell_style, "background": "#4096ff"}
    return dac.Row(
        [
            dac.Col(
                "Col",
                xs={"span": 5, "offset": 1},
                lg={"span": 6, "offset": 2},
                style=cell_style,
            ),
            dac.Col(
                "Col",
                xs={"span": 11, "offset": 1},
                lg={"span": 6, "offset": 2},
                style=alt_cell_style,
            ),
            dac.Col(
                "Col",
                xs={"span": 5, "offset": 1},
                lg={"span": 6, "offset": 2},
                style=cell_style,
            ),
        ]
    )


def playground():
    marks = {index: str(value) for index, value in enumerate([8, 16, 24, 32, 40, 48])}
    count_marks = {index: str(value) for index, value in enumerate([2, 3, 4, 6, 8, 12])}
    col_style = {
        "border": 0,
        "paddingBlock": 0,
        "backgroundColor": "transparent",
    }
    box_style = {
        "height": 120,
        "lineHeight": "120px",
        "textAlign": "center",
        "color": "#fff",
        "backgroundColor": "#0092ff",
        "borderRadius": 4,
    }
    code_style = {
        "direction": "ltr",
        "padding": "8px 16px",
        "overflowX": "auto",
        "backgroundColor": "rgba(128, 128, 128, 0.08)",
        "borderRadius": 6,
    }

    def columns(prefix, repeats=1):
        return [
            dac.Col(
                html.Div("列", style=box_style),
                span=6,
                style=col_style,
            )
            for index in range(4 * repeats)
        ]

    initial_col_code = "\n".join("        dac.Col(span=6)," for _ in range(4))
    return dac.Flex(
        [
            html.Span(["水平间隔（px）：", html.Code(16, id="grid-playground-horizontal-value")]),
            html.Div(
                dac.Slider(id="grid-playground-horizontal", min=0, max=5, step=None, value=1, marks=marks),
                style={"width": "50%"},
            ),
            html.Span(["垂直间隔（px）：", html.Code(16, id="grid-playground-vertical-value")]),
            html.Div(
                dac.Slider(id="grid-playground-vertical", min=0, max=5, step=None, value=1, marks=marks),
                style={"width": "50%"},
            ),
            html.Span("列数："),
            html.Div(
                dac.Slider(id="grid-playground-count", min=0, max=5, step=None, value=2, marks=count_marks),
                style={"width": "50%", "marginBottom": 48},
            ),
            dac.Row(
                columns("row", 2),
                id="grid-playground-row",
                gutter=[16, 16],
            ),
            html.Span("另一行："),
            dac.Row(
                columns("another"),
                id="grid-playground-another-row",
                gutter=[16, 16],
            ),
            dac.Prism(
                f"dac.Row(\n    [\n{initial_col_code}\n{initial_col_code}\n    ],\n    gutter=[16, 16],\n)",
                id="grid-playground-code",
                style=code_style,
                language="python",
                theme="system",
            ),
            dac.Prism(
                f"dac.Row(\n    [\n{initial_col_code}\n    ],\n    gutter=[16, 16],\n)",
                id="grid-playground-another-code",
                style=code_style,
                language="python",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def use_breakpoint():
    return dac.Flex(
        [
            dac.GridBreakpoint(id="grid-breakpoint-state", refreshOnChange=True),
            html.Div(id="grid-breakpoint-output"),
            dac.Text("调整浏览器窗口大小以更新当前生效的断点", type="secondary"),
        ],
        vertical=True,
        gap="small",
    )


DEMOS = (
    DemoSpec("grid-basic", "grid", "基础栅格", "从堆叠到水平排列的基础网格布局", basic),
    DemoSpec("grid-gutter", "grid", "区块间隔", "使用 gutter 设置水平、垂直和响应式间隔", gutter),
    DemoSpec("grid-offset", "grid", "左右偏移", "使用 offset 将列向右偏移", offset),
    DemoSpec("grid-sort", "grid", "栅格排序", "使用 push 和 pull 改变列的视觉顺序", sort),
    DemoSpec("grid-flex", "grid", "排版", "使用 justify 设置列在主轴上的排列方式", flex),
    DemoSpec("grid-flex-align", "grid", "对齐", "使用 align 设置列在交叉轴上的对齐方式", flex_align),
    DemoSpec("grid-flex-order", "grid", "排序", "使用 order 和响应式 order 调整列顺序", flex_order),
    DemoSpec("grid-flex-stretch", "grid", "Flex 填充", "使用 flex 设置列的填充和固定宽度", flex_stretch),
    DemoSpec("grid-responsive", "grid", "响应式布局", "按断点设置列占据的栅格数", responsive),
    DemoSpec(
        "grid-responsive-flex",
        "grid",
        "Flex 响应式布局",
        "按断点设置 flex 百分比实现响应式布局",
        responsive_flex,
    ),
    DemoSpec("grid-responsive-more", "grid", "其他属性的响应式", "span 和 offset 均支持响应式对象", responsive_more),
    DemoSpec(
        "grid-playground",
        "grid",
        "栅格配置器",
        "调整间隔和列数并通过 Dash 回调更新栅格",
        playground,
        python_callback=PLAYGROUND_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "grid-use-breakpoint",
        "grid",
        "useBreakpoint Hook",
        "GridBreakpoint 将当前断点状态暴露给 Dash 回调",
        use_breakpoint,
        python_callback=BREAKPOINT_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("grid-playground-row", "children"),
        Output("grid-playground-row", "gutter"),
        Output("grid-playground-another-row", "children"),
        Output("grid-playground-another-row", "gutter"),
        Output("grid-playground-horizontal-value", "children"),
        Output("grid-playground-vertical-value", "children"),
        Output("grid-playground-code", "code"),
        Output("grid-playground-another-code", "code"),
        inputs={
            "horizontal_index": Input("grid-playground-horizontal", "value"),
            "vertical_index": Input("grid-playground-vertical", "value"),
            "count_index": Input("grid-playground-count", "value"),
            "preferences": Input("usage-preferences", "data"),
        },
    )
    def update_grid(horizontal_index, vertical_index, count_index, preferences):
        gutters = [8, 16, 24, 32, 40, 48]
        counts = [2, 3, 4, 6, 8, 12]
        horizontal = gutters[horizontal_index]
        vertical = gutters[vertical_index]
        count = counts[count_index]
        span = 24 // count
        gutter = [horizontal, vertical]
        column_text = "Column" if (preferences or {}).get("locale") == "en-us" else "列"
        col_style = {
            "border": 0,
            "paddingBlock": 0,
            "backgroundColor": "transparent",
        }
        box_style = {
            "height": 120,
            "lineHeight": "120px",
            "textAlign": "center",
            "color": "#fff",
            "backgroundColor": "#0092ff",
            "borderRadius": 4,
        }

        def columns(prefix, repeats=1):
            return [
                dac.Col(
                    html.Div(column_text, style=box_style),
                    span=span,
                    style=col_style,
                )
                for index in range(count * repeats)
            ]

        def code(repeats=1):
            col_code = "\n".join(f"        dac.Col(span={span})," for _ in range(count * repeats))
            return f"dac.Row(\n    [\n{col_code}\n    ],\n    gutter={gutter},\n)"

        return (
            columns("row", 2),
            gutter,
            columns("another"),
            gutter,
            horizontal,
            vertical,
            code(2),
            code(),
        )

    @app.callback(
        Output("grid-breakpoint-output", "children"),
        Input("grid-breakpoint-state", "activeBreakpoints"),
    )
    def show_breakpoints(active_breakpoints):
        active = set(active_breakpoints or [])
        return [
            dac.Tag(name, color="blue" if name in active else "default") for name in ("xs", "sm", "md", "lg", "xl", "xxl", "xxxl")
        ]
