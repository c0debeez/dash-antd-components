from __future__ import annotations

from typing import Literal

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec

CONTENT = "这是气泡卡片的内容"
TITLE = "标题"
PopoverPlacement = Literal[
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
PLACEMENTS: tuple[PopoverPlacement, ...] = (
    "topLeft",
    "top",
    "topRight",
    "leftTop",
    "rightTop",
    "left",
    "right",
    "leftBottom",
    "rightBottom",
    "bottomLeft",
    "bottom",
    "bottomRight",
)


def basic():
    return dac.Popover(
        dac.Button("悬停查看"),
        title=TITLE,
        content=CONTENT,
    )


def trigger():
    return dac.Space(
        [
            dac.Popover(
                dac.Button("悬停"),
                content=CONTENT,
                title=TITLE,
                trigger="hover",
            ),
            dac.Popover(
                dac.Button("聚焦"),
                content=CONTENT,
                title=TITLE,
                trigger="focus",
            ),
            dac.Popover(
                dac.Button("点击"),
                content=CONTENT,
                title=TITLE,
                trigger="click",
            ),
            dac.Popover(
                dac.Button("右键"),
                content=CONTENT,
                title=TITLE,
                trigger="contextMenu",
            ),
        ],
        wrap=True,
    )


def placement():
    return dac.Flex(
        [
            dac.Popover(
                dac.Button(placement),
                content=CONTENT,
                placement=placement,
            )
            for placement in PLACEMENTS
        ],
        gap="small",
        wrap=True,
        style={"maxWidth": 640},
    )


def arrow():
    return dac.Space(
        [
            dac.Popover(
                dac.Button("显示箭头"),
                content=CONTENT,
                arrow=True,
            ),
            dac.Popover(
                dac.Button("隐藏箭头"),
                content=CONTENT,
                arrow=False,
            ),
            dac.Popover(
                dac.Button("箭头指向中心"),
                content=CONTENT,
                arrow={"pointAtCenter": True},
            ),
        ],
        wrap=True,
    )


def edge_shift():
    return html.Div(
        [
            html.Div(style={"width": "200%", "height": 420}),
            html.Div(
                dac.Popover(
                    dac.Button("滚动示例区域", type="primary"),
                    title="贴边偏移",
                    content="靠近边缘时，气泡卡片会调整位置。",
                    open=True,
                    getPopupContainer={"function": "dataDisplayPopover.scrollViewport"},
                    styles={"root": {"pointerEvents": "none"}},
                ),
                style={"position": "absolute", "top": 140, "left": "40%"},
            ),
        ],
        id="popover-shift-viewport",
        style={"overflow": "auto", "position": "relative", "height": 215, "border": "1px solid var(--ant-color-border)"},
    )


def controlled():
    return dac.Popover(
        dac.Button("点击打开"),
        id="popover-controlled",
        title=TITLE,
        content=dac.Flex(
            [
                html.Span(CONTENT),
                dac.Button(
                    "关闭",
                    id="popover-controlled-close",
                    type="link",
                    size="small",
                ),
            ],
            vertical=True,
            align="start",
        ),
        trigger="click",
        open=False,
    )


def hover_click():
    return dac.Popover(
        dac.Popover(
            dac.Button("悬停并点击"),
            title="点击卡片",
            content="点击触发的内容",
            trigger="click",
        ),
        title="悬停卡片",
        content="悬停触发的内容",
        trigger="hover",
    )


def semantic_style():
    return dac.Space(
        [
            dac.Popover(
                dac.Button("对象样式"),
                title=TITLE,
                content=CONTENT,
                classNames={"root": "popover-semantic-root"},
                styles={
                    "container": {
                        "border": "2px dashed var(--ant-color-primary)",
                    },
                    "title": {"color": "var(--ant-color-primary)"},
                },
            ),
            dac.Popover(
                dac.Button("Python 样式"),
                title=TITLE,
                content=CONTENT,
                classNames={"root": "popover-semantic-function-root", "container": "popover-semantic-function-container"},
                styles={
                    "container": {
                        "border": "2px dashed var(--ant-color-success)",
                        "boxShadow": "var(--ant-box-shadow-secondary)",
                    },
                    "title": {"color": "var(--ant-color-success)"},
                },
            ),
        ]
    )


def dash_state():
    return dac.Flex(
        [
            dac.Popover(
                dac.Button("切换气泡卡片"),
                id="popover-state",
                title=TITLE,
                content=CONTENT,
                trigger="click",
                open=False,
                persistence=True,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "open=False",
                            id="popover-state-output",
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


CONTROLLED_CALLBACK = """
@app.callback(
    Output("popover-controlled", "open"),
    Input("popover-controlled-close", "n_clicks"),
    prevent_initial_call=True,
)
def close_popover(_):
    return False
"""

STATE_CALLBACK = """
@app.callback(
    Output("popover-state-output", "code"),
    Input("popover-state", "open"),
)
def show_popover_state(opened):
    return f"open={opened!r}"
"""

EDGE_SHIFT_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataDisplayPopover = dacfuncs.dataDisplayPopover || {};
dacfuncs.dataDisplayPopover.scrollViewport = function (trigger) {
    return trigger?.closest("#popover-shift-viewport") || document.getElementById("popover-shift-viewport") || document.body;
};
"""


DEMOS = (
    DemoSpec("popover-basic", "popover", "基本", "最简单的气泡卡片用法", basic),
    DemoSpec("popover-trigger", "popover", "四种触发方式", "支持悬停、聚焦、点击和右键触发", trigger),
    DemoSpec(
        "popover-placement",
        "popover",
        "位置",
        "气泡卡片支持十二个方向",
        placement,
    ),
    DemoSpec("popover-arrow", "popover", "箭头展示", "控制箭头显示及其指向位置", arrow),
    DemoSpec(
        "popover-shift",
        "popover",
        "贴边偏移",
        "滚动示例区域，观察常开的气泡卡片在边缘翻转并偏移。",
        edge_shift,
        javascript=EDGE_SHIFT_JS,
    ),
    DemoSpec(
        "popover-controlled",
        "popover",
        "从浮层内关闭",
        "通过受控 open 状态从卡片内部关闭浮层",
        controlled,
        python_callback=CONTROLLED_CALLBACK,
    ),
    DemoSpec(
        "popover-hover-click",
        "popover",
        "悬停点击弹出窗口",
        "组合悬停和点击触发的气泡卡片",
        hover_click,
    ),
    DemoSpec(
        "popover-semantic-style",
        "popover",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
    DemoSpec(
        "popover-dash-state",
        "popover",
        "Dash 状态回调",
        "监听受控 open 状态并持久化用户选择",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
