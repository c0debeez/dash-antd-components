from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec

GRADIENT_PALETTES = {
    "ocean": [
        {"color": "#1677ff", "percent": 0},
        {"color": "#36cfc9", "percent": 52},
        {"color": "#95de64", "percent": 100},
    ],
    "sunset": [
        {"color": "#ff7a45", "percent": 0},
        {"color": "#ff4d4f", "percent": 49},
        {"color": "#ff85c0", "percent": 100},
    ],
    "aurora": [
        {"color": "#7c3aed", "percent": 0},
        {"color": "#06b6d4", "percent": 57},
        {"color": "#67e8f9", "percent": 100},
    ],
    "forest": [
        {"color": "#22c55e", "percent": 0},
        {"color": "#a3e635", "percent": 54},
        {"color": "#facc15", "percent": 100},
    ],
    "ember": [
        {"color": "#fa541c", "percent": 0},
        {"color": "#ff7875", "percent": 46},
        {"color": "#ffd666", "percent": 100},
    ],
    "nebula": [
        {"color": "#2f54eb", "percent": 0},
        {"color": "#722ed1", "percent": 44},
        {"color": "#ff85c0", "percent": 100},
    ],
}


def panel(title, description, *, class_name="min-h-36"):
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
        panel(
            "工作区概览",
            "在一个面板中查看任务状态、部署健康度和最近的自动化活动。",
        )
    )


def hover():
    return dac.BorderBeam(
        panel(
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
    return dac.Flex(
        [
            dac.Segmented(
                id="border-beam-palette",
                options=[
                    {"label": "海洋", "value": "ocean"},
                    {"label": "日落", "value": "sunset"},
                    {"label": "极光", "value": "aurora"},
                    {"label": "森林", "value": "forest"},
                    {"label": "余烬", "value": "ember"},
                    {"label": "星云", "value": "nebula"},
                ],
                value="ocean",
                block=True,
            ),
            dac.BorderBeam(
                panel("BorderBeam", "停靠点使用公开的 0 到 100 输入范围。", class_name="min-h-40"),
                id="border-beam-gradient-preview",
                color=GRADIENT_PALETTES["ocean"],
            ),
        ],
        gap="middle",
        vertical=True,
        style={"maxWidth": 560},
    )


def duration():
    return dac.Flex(
        [
            dac.BorderBeam(panel("快速", "3 秒", class_name="min-h-28 min-w-44"), duration=3),
            dac.BorderBeam(panel("默认", "6 秒", class_name="min-h-28 min-w-44"), duration=6),
            dac.BorderBeam(panel("缓慢", "12 秒", class_name="min-h-28 min-w-44"), duration=12),
        ],
        gap="middle",
        wrap=True,
    )


def size():
    return dac.Flex(
        [
            dac.BorderBeam(panel("紧凑", "56px", class_name="min-h-28 min-w-44"), size=56),
            dac.BorderBeam(panel("默认", "100px", class_name="min-h-28 min-w-44"), size=100),
            dac.BorderBeam(panel("扩展", "160px", class_name="min-h-28 min-w-44"), size=160),
        ],
        gap="middle",
        wrap=True,
    )


def line_width():
    return dac.BorderBeam(
        panel(
            "自定义线宽",
            "将 lineWidth 设置为 3，使流光宽度与容器边框相匹配。",
        ),
        lineWidth=3,
    )


def count():
    return dac.BorderBeam(
        panel(
            "多条流光",
            "count=3 会沿容器边缘均匀分布三条流光。",
        ),
        count=3,
        color=[
            {"color": "#1677ff", "percent": 0},
            {"color": "#13c2c2", "percent": 100},
        ],
    )


def beam_items():
    return dac.BorderBeam(
        panel("BorderBeam", "items", class_name="min-h-40"),
        duration=8,
        items=[
            {"color": "#1677ff", "lineWidth": 2, "size": 80},
            {"color": [{"color": "#13c2c2", "percent": 0}, {"color": "#52c41a", "percent": 100}], "lineWidth": 3, "size": 160},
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
                panel("Dash 动态配置", "回调会同步更新 duration、size 和 color。"),
                id="border-beam-dash",
                duration=6,
                size=100,
                color="#1677ff",
            ),
            dac.Highlight(
                "duration=6, size=100, color=#1677ff",
                id="border-beam-state",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="plain",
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
        "切换六组渐变配色，color 的 percent 使用 0 到 100 的输入范围",
        gradient,
        python_callback="""
@app.callback(
    Output("border-beam-gradient-preview", "color"),
    Input("border-beam-palette", "value"),
)
def select_border_beam_palette(palette):
    return GRADIENT_PALETTES.get(palette, GRADIENT_PALETTES["ocean"])
""",
        python_callback_dependencies=("GRADIENT_PALETTES",),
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
        "size 控制流光可见段的尺寸，数字值按像素处理",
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
    DemoSpec("border-beam-items", "border-beam", "独立流光配置", "通过 items 为每条流光设置颜色、线宽和尺寸。", beam_items),
)
