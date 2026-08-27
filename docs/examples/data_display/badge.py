from __future__ import annotations

from typing import Literal

from dash import Input, Output, ctx, html

import dash_antd_components as dac

from ..spec import DemoSpec

BadgeStatus = Literal["default", "success", "processing", "error", "warning"]

PRESET_COLORS = [
    "pink",
    "red",
    "yellow",
    "orange",
    "cyan",
    "green",
    "blue",
    "purple",
    "geekblue",
    "magenta",
    "volcano",
    "gold",
    "lime",
]


def _square_avatar():
    return dac.Avatar(shape="square", size="large")


def basic():
    return dac.Flex(
        [
            dac.Badge(_square_avatar(), count=5),
            dac.Badge(_square_avatar(), count=0, showZero=True),
            dac.Badge(
                _square_avatar(),
                count=dac.Icon(icon="clock-circle-outlined", style={"color": "#f5222d"}),
            ),
        ],
        wrap=True,
        gap="large",
        align="center",
    )


def standalone():
    return dac.Flex(
        [
            dac.Switch(id="badge-standalone-switch", checked=True),
            dac.Badge(id="badge-standalone-warning", count=11, showZero=True, color="#faad14"),
            dac.Badge(id="badge-standalone-default", count=25),
            dac.Badge(
                id="badge-standalone-icon",
                count=dac.Icon(icon="clock-circle-outlined", style={"color": "#f5222d"}),
            ),
            dac.Badge(
                id="badge-standalone-custom",
                count=109,
                style={"backgroundColor": "#52c41a"},
            ),
        ],
        wrap=True,
        gap="large",
        align="center",
    )


def overflow():
    return dac.Flex(
        [
            dac.Badge(_square_avatar(), count=99),
            dac.Badge(_square_avatar(), count=100),
            dac.Badge(_square_avatar(), count=99, overflowCount=10),
            dac.Badge(_square_avatar(), count=1000, overflowCount=999),
        ],
        wrap=True,
        gap="large",
        align="center",
    )


def dot():
    return dac.Flex(
        [
            dac.Badge(dac.Icon(icon="notification-outlined", style={"fontSize": 16}), dot=True),
            dac.Badge(html.A("链接内容", href="#"), dot=True),
        ],
        wrap=True,
        gap="large",
        align="center",
    )


def dynamic():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Badge(_square_avatar(), id="badge-dynamic-count", count=5),
                    dac.CompactSpace(
                        [
                            dac.Button(icon=dac.Icon(icon="minus-outlined"), id="badge-decrease"),
                            dac.Button(icon=dac.Icon(icon="plus-outlined"), id="badge-increase"),
                            dac.Button(icon=dac.Icon(icon="question-outlined"), id="badge-random"),
                        ]
                    ),
                ],
                gap="large",
                align="center",
            ),
            dac.Flex(
                [
                    dac.Badge(_square_avatar(), id="badge-dynamic-dot", dot=True),
                    dac.Switch(id="badge-dot-switch", checked=True),
                ],
                gap="large",
                align="center",
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "count=5\ndot=True",
                            id="badge-dynamic-output",
                            className="m-0 rounded bg-(--ant-color-fill-quaternary) p-3",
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
        gap="large",
    )


def link():
    return html.A(
        dac.Badge(_square_avatar(), count=5),
        href="https://ant.design",
        target="_blank",
    )


def offset():
    return dac.Badge(_square_avatar(), count=5, offset=[10, 10])


def sizes():
    return dac.Flex(
        [
            dac.Badge(_square_avatar(), size="medium", count=5),
            dac.Badge(_square_avatar(), size="small", count=5),
        ],
        gap="large",
        align="center",
    )


def status():
    states: tuple[BadgeStatus, ...] = ("success", "error", "default", "processing", "warning")
    labels = ("成功", "错误", "默认", "处理中", "警告")
    return dac.Flex(
        [
            dac.Flex([dac.Badge(status=value) for value in states], gap="medium"),
            dac.Flex(
                [dac.Badge(status=value, text=label) for value, label in zip(states, labels, strict=True)],
                vertical=True,
                gap="small",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def colorful():
    return dac.Flex(
        [
            dac.Divider("预设颜色", titlePlacement="start"),
            dac.Flex(
                [dac.Badge(color=color, text=color) for color in PRESET_COLORS],
                vertical=True,
                gap="small",
            ),
            dac.Divider("自定义颜色", titlePlacement="start"),
            dac.Flex(
                [
                    dac.Badge(color="#f50", text="#f50"),
                    dac.Badge(color="rgb(45, 183, 245)", text="rgb(45, 183, 245)"),
                    dac.Badge(color="hsl(102, 53%, 61%)", text="hsl(102, 53%, 61%)"),
                    dac.Badge(color="hwb(205 6% 9%)", text="hwb(205 6% 9%)"),
                ],
                vertical=True,
                gap="small",
            ),
        ],
        vertical=True,
        gap="small",
        className="w-full",
    )


def ribbon():
    colors: list[str | None] = [None, "pink", "red", "cyan", "green", "purple", "volcano", "magenta"]
    return dac.Flex(
        [
            dac.Ribbon(
                dac.Card(
                    "并举起望远镜。",
                    title="推开窗户",
                    size="small",
                    className="min-w-64",
                ),
                text="Hippies",
                color=color,
            )
            for color in colors
        ],
        wrap=True,
        gap="large",
        className="w-full",
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Badge(
                        _square_avatar(),
                        size="small",
                        count=5,
                        classNames={"indicator": "text-[10px]"},
                        styles={"root": {"borderRadius": 8}},
                    ),
                    dac.Badge(
                        _square_avatar(),
                        count=5,
                        classNames={"indicator": "font-bold"},
                        styles={
                            "indicator": {
                                "fontSize": 14,
                                "backgroundColor": "var(--ant-color-primary)",
                            }
                        },
                    ),
                ],
                gap="large",
            ),
            dac.Ribbon(
                dac.Card(
                    "这张卡片使用语义化 classNames 和 styles。",
                    title="自定义缎带卡片",
                    size="small",
                ),
                text="自定义缎带",
                color="#696FC7",
                classNames={"root": "rounded-lg border border-[var(--ant-color-border)]"},
                styles={
                    "content": {"fontWeight": "bold"},
                    "indicator": {"boxShadow": "0 2px 4px rgba(0,0,0,0.1)"},
                },
            ),
        ],
        vertical=True,
        gap="large",
    )


def title():
    return dac.Flex(
        [
            dac.Badge(_square_avatar(), count=5, title="自定义悬停文字"),
            dac.Badge(_square_avatar(), count=-5, title="负数"),
        ],
        gap="large",
        align="center",
    )


STANDALONE_CALLBACK = """
@app.callback(
    Output("badge-standalone-warning", "count"),
    Output("badge-standalone-default", "count"),
    Output("badge-standalone-icon", "count"),
    Output("badge-standalone-custom", "count"),
    Input("badge-standalone-switch", "checked"),
)
def toggle_standalone_badges(show):
    icon = dac.Icon(icon="clock-circle-outlined", style={"color": "#f5222d"})
    return (11, 25, icon, 109) if show else (0, 0, 0, 0)
"""

DYNAMIC_CALLBACK = """
@app.callback(
    Output("badge-dynamic-count", "count"),
    Output("badge-dynamic-dot", "dot"),
    Output("badge-dynamic-output", "code"),
    Input("badge-decrease", "n_clicks"),
    Input("badge-increase", "n_clicks"),
    Input("badge-random", "n_clicks"),
    Input("badge-dot-switch", "checked"),
    prevent_initial_call=True,
)
def update_badge_count(decrease, increase, random_clicks, dot):
    if ctx.triggered_id == "badge-decrease":
        count = max(0, 5 + (increase or 0) - (decrease or 0))
    elif ctx.triggered_id == "badge-random":
        count = (random_clicks * 37) % 100
    else:
        count = 5 + (increase or 0) - (decrease or 0)
    return count, dot, f"count={count}\\ndot={dot}"
"""

DEMOS = (
    DemoSpec("badge-basic", "badge", "基本", "展示数字、零值和图标内容的徽标", basic),
    DemoSpec(
        "badge-standalone",
        "badge",
        "独立使用",
        "不包裹元素时独立展示，并通过 Switch 控制内容",
        standalone,
        python_callback=STANDALONE_CALLBACK,
        source="dash",
    ),
    DemoSpec("badge-overflow", "badge", "封顶数字", "使用 overflowCount 限制最大显示数字", overflow),
    DemoSpec("badge-dot", "badge", "讨嫌的小红点", "只显示提醒红点而不显示具体数字", dot),
    DemoSpec(
        "badge-dynamic",
        "badge",
        "动态",
        "通过 Dash 回调更新数字和红点状态",
        dynamic,
        python_callback=DYNAMIC_CALLBACK,
        source="dash",
    ),
    DemoSpec("badge-link", "badge", "可点击", "使用链接包裹徽标内容", link),
    DemoSpec("badge-offset", "badge", "自定义位置偏移", "通过 offset 调整徽标位置", offset),
    DemoSpec("badge-size", "badge", "大小", "设置数字徽标的中号和小号尺寸", sizes),
    DemoSpec("badge-status", "badge", "状态点", "展示五种预设状态及其文字", status),
    DemoSpec("badge-colorful", "badge", "多彩徽标", "使用预设颜色或自定义颜色值", colorful, wide=True),
    DemoSpec("badge-ribbon", "badge", "缎带", "在卡片上展示不同颜色的缎带徽标", ribbon, wide=True),
    DemoSpec(
        "badge-style-class",
        "badge",
        "自定义语义结构的样式和类",
        "通过 classNames 和 styles 定制 Badge 与 Ribbon",
        semantic_style,
        wide=True,
    ),
    DemoSpec("badge-title", "badge", "自定义标题", "设置鼠标悬停时显示的原生 title", title),
)


def register_callbacks(app):
    @app.callback(
        Output("badge-standalone-warning", "count"),
        Output("badge-standalone-default", "count"),
        Output("badge-standalone-icon", "count"),
        Output("badge-standalone-custom", "count"),
        Input("badge-standalone-switch", "checked"),
    )
    def toggle_standalone_badges(show):
        icon = dac.Icon(icon="clock-circle-outlined", style={"color": "#f5222d"})
        return (11, 25, icon, 109) if show else (0, 0, 0, 0)

    @app.callback(
        Output("badge-dynamic-count", "count"),
        Output("badge-dynamic-dot", "dot"),
        Output("badge-dynamic-output", "code"),
        prevent_initial_call=True,
        inputs={
            "decrease": Input("badge-decrease", "n_clicks"),
            "increase": Input("badge-increase", "n_clicks"),
            "random_clicks": Input("badge-random", "n_clicks"),
            "dot": Input("badge-dot-switch", "checked"),
        },
    )
    def update_badge_count(decrease, increase, random_clicks, dot):
        if ctx.triggered_id == "badge-decrease":
            count = max(0, 5 + (increase or 0) - (decrease or 0))
        elif ctx.triggered_id == "badge-random":
            count = (random_clicks * 37) % 100
        else:
            count = 5 + (increase or 0) - (decrease or 0)
        return count, dot, f"count={count}\ndot={dot}"
