from __future__ import annotations

from typing import Literal

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec

TooltipPlacement = Literal[
    "top",
    "bottom",
    "topLeft",
    "topRight",
    "bottomLeft",
    "bottomRight",
    "left",
    "leftTop",
    "leftBottom",
    "right",
    "rightTop",
    "rightBottom",
]
PLACEMENTS: tuple[TooltipPlacement, ...] = (
    "topLeft",
    "top",
    "topRight",
    "leftTop",
    "left",
    "leftBottom",
    "rightTop",
    "right",
    "rightBottom",
    "bottomLeft",
    "bottom",
    "bottomRight",
)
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
CUSTOM_COLORS = ["#f50", "#2db7f5", "#87d068", "#108ee9"]


def basic():
    return dac.Tooltip(
        html.Span("鼠标移入时显示文字提示。"),
        title="提示文字",
    )


def unique():
    return dac.ConfigProvider(
        dac.Flex(
            [
                dac.Tooltip(dac.Button("按钮"), title="你好，Ant Design！"),
                dac.Tooltip(
                    dac.Button("按钮"),
                    title="你好，Ant Design！",
                    placement="bottom",
                ),
            ],
            gap="small",
            justify="center",
        ),
        tooltip={"unique": True},
    )


def placement():
    return dac.Flex(
        [
            dac.Tooltip(
                dac.Button(placement, style={"width": 96}),
                title="提示文字",
                placement=placement,
            )
            for placement in PLACEMENTS
        ],
        wrap=True,
        gap="small",
        justify="center",
        style={"maxWidth": 520},
    )


def arrow():
    return dac.Flex(
        [
            dac.Segmented(
                id="tooltip-arrow-control",
                value="show",
                options=[
                    {"label": "显示", "value": "show"},
                    {"label": "隐藏", "value": "hide"},
                    {"label": "居中", "value": "center"},
                ],
                style={"width": "fit-content"},
            ),
            dac.Tooltip(
                dac.Button("查看箭头"),
                id="tooltip-arrow",
                title="提示文字",
                arrow=True,
                open=True,
            ),
        ],
        vertical=True,
        gap="large",
        align="center",
        style={"paddingTop": 36},
    )


def auto_adjust():
    return html.Div(
        dac.Flex(
            [
                dac.Tooltip(
                    dac.Button("左上"),
                    title="贴边时自动调整位置",
                    placement="topLeft",
                ),
                dac.Tooltip(
                    dac.Button("右上"),
                    title="贴边时自动调整位置",
                    placement="topRight",
                ),
                dac.Tooltip(
                    dac.Button("左下"),
                    title="贴边时自动调整位置",
                    placement="bottomLeft",
                ),
                dac.Tooltip(
                    dac.Button("右下"),
                    title="贴边时自动调整位置",
                    placement="bottomRight",
                ),
            ],
            justify="space-between",
            wrap=True,
            gap="large",
        ),
        style={
            "width": "100%",
            "maxWidth": 520,
            "padding": 20,
            "overflow": "hidden",
            "border": "1px solid var(--ant-color-border)",
            "borderRadius": "var(--ant-border-radius)",
        },
    )


def edge_shift():
    return html.Div(
        [
            html.Div(style={"width": "200%", "height": 420}),
            html.Div(
                dac.Tooltip(
                    dac.Button("滚动示例区域", type="primary"),
                    title="靠近边缘时，文字提示会调整位置。",
                    open=True,
                    getPopupContainer={"function": "dataDisplayTooltip.scrollViewport"},
                    styles={"root": {"pointerEvents": "none"}},
                ),
                style={"position": "absolute", "top": 140, "left": "40%"},
            ),
        ],
        id="tooltip-shift-viewport",
        style={"overflow": "auto", "position": "relative", "height": 215, "border": "1px solid var(--ant-color-border)"},
    )


def force_align():
    return dac.Flex(
        [
            dac.Button("模拟异步加载", id="tooltip-align-load"),
            html.Div("异步内容加载完成。", id="tooltip-align-content", style={"display": "none"}),
            dac.Tooltip(
                dac.Button("触发元素", id="tooltip-align-trigger"),
                title="布局变化后仍与触发元素对齐。",
                id="tooltip-align-popup",
                open=True,
                trigger=[],
                classNames={"root": "tooltip-align-preview"},
                styles={"root": {"pointerEvents": "none"}},
            ),
        ],
        vertical=True,
        align="start",
        gap="middle",
        style={"minHeight": 175},
    )


def colorful():
    return dac.Flex(
        [
            dac.Divider("预设颜色", titlePlacement="start"),
            dac.Flex(
                [dac.Tooltip(dac.Button(color), title="提示文字", color=color) for color in PRESET_COLORS],
                wrap=True,
                gap="small",
            ),
            dac.Divider("自定义颜色", titlePlacement="start"),
            dac.Flex(
                [dac.Tooltip(dac.Button(color), title="提示文字", color=color) for color in CUSTOM_COLORS],
                wrap=True,
                gap="small",
            ),
        ],
        vertical=True,
    )


def disabled():
    return dac.Tooltip(
        dac.Button("启用", id="tooltip-disabled-button"),
        id="tooltip-disabled",
        title=None,
    )


def custom_child():
    return dac.Tooltip(
        html.Span(
            "这是一个可接收鼠标、指针和聚焦事件的自定义子节点。",
            tabIndex=0,
            style={"display": "inline-block", "cursor": "help"},
        ),
        title="提示文字",
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Tooltip(
                dac.Button("对象样式"),
                title="对象提示",
                arrow=False,
                classNames={"root": "tooltip-semantic-root"},
                styles={
                    "container": {
                        "borderRadius": 12,
                        "boxShadow": "inset 0 0 8px var(--ant-color-border)",
                    }
                },
            ),
            dac.Tooltip(
                dac.Button("Python 样式", type="primary"),
                title="Python 提示",
                arrow=False,
                classNames={"root": "tooltip-semantic-root"},
                styles={
                    "container": {
                        "backgroundColor": "var(--ant-color-primary)",
                        "padding": 12,
                        "color": "var(--ant-color-text-light-solid)",
                        "borderRadius": "var(--ant-border-radius)",
                    }
                },
            ),
        ],
        gap="medium",
        wrap=True,
    )


def dash_state():
    return dac.Flex(
        [
            dac.Switch(
                id="tooltip-state-switch",
                checked=False,
                checkedChildren="打开",
                unCheckedChildren="关闭",
            ),
            dac.Tooltip(
                dac.Button("受控文字提示"),
                id="tooltip-state",
                title="由 Dash 控制的提示",
                trigger="click",
                open=False,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "open=False",
                            id="tooltip-state-output",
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
    )


ARROW_CALLBACK = """
@app.callback(
    Output("tooltip-arrow", "arrow"),
    Input("tooltip-arrow-control", "value"),
)
def update_tooltip_arrow(value):
    if value == "hide":
        return False
    if value == "center":
        return {"pointAtCenter": True}
    return True
"""

DISABLED_CALLBACK = """
@app.callback(
    Output("tooltip-disabled", "title"),
    Output("tooltip-disabled-button", "children"),
    Input("tooltip-disabled-button", "n_clicks"),
)
def toggle_tooltip(n_clicks):
    disabled = not bool((n_clicks or 0) % 2)
    return (None, "启用") if disabled else ("提示文字", "禁用")
"""

STATE_CALLBACK = """
@app.callback(
    Output("tooltip-state", "open"),
    Output("tooltip-state-output", "code"),
    Input("tooltip-state-switch", "checked"),
)
def update_tooltip_state(opened):
    return opened, f"open={opened!r}"
"""

EDGE_SHIFT_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataDisplayTooltip = dacfuncs.dataDisplayTooltip || {};
dacfuncs.dataDisplayTooltip.scrollViewport = function (trigger) {
    return trigger?.closest("#tooltip-shift-viewport") || document.getElementById("tooltip-shift-viewport") || document.body;
};
"""

FORCE_ALIGN_JS = """
async function (clicks) {
    await new Promise((resolve) => setTimeout(resolve, 750));
    const style = clicks % 2 ? {height: 72} : {display: "none"};
    return [style, clicks];
}
""".strip()

FORCE_ALIGN_CALLBACK = f"""
from dash import Input, Output

app.clientside_callback(
    {FORCE_ALIGN_JS!r},
    Output("tooltip-align-content", "style"),
    Output("tooltip-align-popup", "forceAlign"),
    Input("tooltip-align-load", "n_clicks"),
    prevent_initial_call=True,
)
"""


DEMOS = (
    DemoSpec("tooltip-basic", "tooltip", "基本", "最简单的文字提示用法", basic),
    DemoSpec("tooltip-unique", "tooltip", "平滑过渡", "同一配置范围内只显示一个文字提示", unique),
    DemoSpec("tooltip-placement", "tooltip", "位置", "文字提示支持十二个方向", placement),
    DemoSpec(
        "tooltip-arrow",
        "tooltip",
        "箭头展示",
        "动态控制箭头的显示和居中定位",
        arrow,
        python_callback=ARROW_CALLBACK,
    ),
    DemoSpec(
        "tooltip-shift",
        "tooltip",
        "贴边偏移",
        "滚动示例区域，观察常开的提示在边缘翻转并偏移。",
        edge_shift,
        javascript=EDGE_SHIFT_JS,
    ),
    DemoSpec(
        "tooltip-auto-adjust",
        "tooltip",
        "自动调整位置",
        "靠近容器边缘时自动调整浮层和箭头位置",
        auto_adjust,
    ),
    DemoSpec(
        "tooltip-force-align",
        "tooltip",
        "布局变化后重新对齐",
        "异步内容改变触发元素的位置，通过 forceAlign 重新对齐常开的提示。",
        force_align,
        javascript=FORCE_ALIGN_JS,
        python_callback=FORCE_ALIGN_CALLBACK,
    ),
    DemoSpec("tooltip-colorful", "tooltip", "多彩文字提示", "使用预设色和自定义色展示提示", colorful),
    DemoSpec(
        "tooltip-disabled",
        "tooltip",
        "禁用",
        "将 title 设为空可禁用文字提示",
        disabled,
        python_callback=DISABLED_CALLBACK,
    ),
    DemoSpec(
        "tooltip-custom-child",
        "tooltip",
        "自定义子组件",
        "自定义子节点需要能够接收 Tooltip 所需事件",
        custom_child,
    ),
    DemoSpec(
        "tooltip-style-class",
        "tooltip",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
    DemoSpec(
        "tooltip-dash-state",
        "tooltip",
        "Dash 状态回调",
        "通过受控 open 属性同步文字提示和回调输出",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
