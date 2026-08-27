from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec


def _panel(title, description, *, class_name="min-h-36"):
    return html.Div(
        [
            dac.Title(title, level=5, className="m-0"),
            dac.Paragraph(description, className="mb-0 text-[var(--ant-color-text-secondary)]"),
        ],
        className=(
            f"{class_name} relative flex flex-col justify-center rounded-lg "
            "border border-solid border-[var(--ant-color-border)] "
            "bg-[var(--ant-color-bg-container)] p-6"
        ),
    )


def basic():
    return dac.BorderBeam(
        _panel(
            "工作区概览",
            "在一个面板中查看任务状态、部署健康度和最近的自动化活动。",
        )
    )


def hover():
    return dac.BorderBeam(
        _panel(
            "悬停卡片",
            "将鼠标移入容器后显示边框流光。",
        ),
        className="opacity-0 transition-opacity group-hover:opacity-100",
    )


def custom_container():
    return dac.BorderBeam(
        html.Div(
            [
                dac.Icon(icon="thunderbolt-outlined", className="text-2xl text-[var(--ant-color-primary)]"),
                dac.Title("自定义容器", level=5, className="mb-1 mt-3"),
                dac.Text("BorderBeam 可以装饰任意提供定位上下文的容器。", type="secondary"),
            ],
            className=(
                "relative min-h-40 rounded-2xl border border-solid "
                "border-[var(--ant-color-border)] bg-[var(--ant-color-fill-quaternary)] p-6"
            ),
        ),
        outset=0,
    )


def gradient():
    palettes = [
        (
            "海洋",
            [
                {"color": "#1677ff", "percent": 0},
                {"color": "#36cfc9", "percent": 52},
                {"color": "#95de64", "percent": 100},
            ],
        ),
        (
            "日落",
            [
                {"color": "#ff4d4f", "percent": 0},
                {"color": "#faad14", "percent": 55},
                {"color": "#fadb14", "percent": 100},
            ],
        ),
        (
            "极光",
            [
                {"color": "#722ed1", "percent": 0},
                {"color": "#eb2f96", "percent": 48},
                {"color": "#13c2c2", "percent": 100},
            ],
        ),
    ]
    return dac.Flex(
        [
            dac.BorderBeam(
                _panel(name, "停靠点使用公开的 0 到 100 输入范围。", class_name="min-h-32"),
                color=colors,
            )
            for name, colors in palettes
        ],
        gap="middle",
        wrap=True,
    )


def duration():
    return dac.Flex(
        [
            dac.BorderBeam(_panel("快速", "3 秒", class_name="min-h-28 min-w-44"), duration=3),
            dac.BorderBeam(_panel("默认", "6 秒", class_name="min-h-28 min-w-44"), duration=6),
            dac.BorderBeam(_panel("缓慢", "12 秒", class_name="min-h-28 min-w-44"), duration=12),
        ],
        gap="middle",
        wrap=True,
    )


def size():
    return dac.Flex(
        [
            dac.BorderBeam(_panel("紧凑", "56px", class_name="min-h-28 min-w-44"), size=56),
            dac.BorderBeam(_panel("默认", "100px", class_name="min-h-28 min-w-44"), size=100),
            dac.BorderBeam(_panel("扩展", "160px", class_name="min-h-28 min-w-44"), size=160),
        ],
        gap="middle",
        wrap=True,
    )


def line_width():
    return dac.BorderBeam(
        _panel(
            "自定义线宽",
            "将 lineWidth 设置为 3，使流光宽度与容器边框相匹配。",
        ),
        lineWidth=3,
    )


def count():
    return dac.BorderBeam(
        _panel(
            "多条流光",
            "count=3 会沿容器边缘均匀分布三条流光。",
        ),
        count=3,
        color=[
            {"color": "#1677ff", "percent": 0},
            {"color": "#13c2c2", "percent": 100},
        ],
    )


def dash_config():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Text("动画时长"),
                    dac.Slider(id="border-beam-duration", min=2, max=12, value=6, style={"width": 180}),
                    dac.Text("流光尺寸"),
                    dac.Slider(id="border-beam-size", min=40, max=180, value=100, style={"width": 180}),
                    dac.ColorPicker(id="border-beam-color", value="#1677ff", showText=True),
                ],
                gap="small",
                wrap=True,
                align="center",
            ),
            dac.BorderBeam(
                _panel("Dash 动态配置", "回调会同步更新 duration、size 和 color。"),
                id="border-beam-dash",
                duration=6,
                size=100,
                color="#1677ff",
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "duration=6, size=100, color=#1677ff",
                            id="border-beam-state",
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
        gap="middle",
        align="stretch",
    )


DASH_CONFIG_CALLBACK = """
@app.callback(
    Output("border-beam-dash", "duration"),
    Output("border-beam-dash", "size"),
    Output("border-beam-dash", "color"),
    Output("border-beam-state", "code"),
    Input("border-beam-duration", "value"),
    Input("border-beam-size", "value"),
    Input("border-beam-color", "value"),
)
def configure_border_beam(duration, size, color):
    state = f"duration={duration}, size={size}, color={color}"
    return duration, size, color, state
"""


DEMOS = (
    DemoSpec(
        "border-beam-basic",
        "border-beam",
        "基础用法",
        "为容器边框添加持续流动的装饰性高亮效果",
        basic,
    ),
    DemoSpec(
        "border-beam-hover",
        "border-beam",
        "鼠标悬浮时显示",
        "默认隐藏流光，鼠标悬浮到容器时显示",
        hover,
    ),
    DemoSpec(
        "border-beam-custom-container",
        "border-beam",
        "自定义容器",
        "宿主容器需要提供 relative 定位上下文",
        custom_container,
    ),
    DemoSpec(
        "border-beam-gradient",
        "border-beam",
        "渐变色",
        "color 支持单色字符串或带 percent 的渐变停靠点数组",
        gradient,
    ),
    DemoSpec(
        "border-beam-duration",
        "border-beam",
        "动画时长",
        "duration 控制流光完成一圈所需的秒数",
        duration,
    ),
    DemoSpec(
        "border-beam-size",
        "border-beam",
        "尺寸",
        "size 控制流光可见段的长度",
        size,
    ),
    DemoSpec(
        "border-beam-line-width",
        "border-beam",
        "线宽",
        "lineWidth 控制流光线宽，数字值按像素处理",
        line_width,
    ),
    DemoSpec(
        "border-beam-count",
        "border-beam",
        "多条流光",
        "通过 count 在容器边缘显示多条均匀分布的流光",
        count,
    ),
    DemoSpec(
        "border-beam-dash-config",
        "border-beam",
        "Dash 动态配置",
        "通过 Dash 回调动态更新动画时长、尺寸和颜色",
        dash_config,
        python_callback=DASH_CONFIG_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("border-beam-dash", "duration"),
        Output("border-beam-dash", "size"),
        Output("border-beam-dash", "color"),
        Output("border-beam-state", "code"),
        inputs={
            "duration": Input("border-beam-duration", "value"),
            "size": Input("border-beam-size", "value"),
            "color": Input("border-beam-color", "value"),
        },
    )
    def configure_border_beam(duration, size, color):
        state = f"duration={duration}, size={size}, color={color}"
        return duration, size, color, state
