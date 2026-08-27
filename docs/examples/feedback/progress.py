from __future__ import annotations

from typing import Any

from dash import Input, Output, State, ctx

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return dac.Flex(
        [
            dac.Progress(percent=30),
            dac.Progress(percent=50, status="active"),
            dac.Progress(percent=70, status="exception"),
            dac.Progress(percent=100),
            dac.Progress(percent=50, showInfo=False),
        ],
        vertical=True,
        gap="small",
    )


def circle():
    return dac.Flex(
        [
            dac.Progress(type="circle", percent=75),
            dac.Progress(type="circle", percent=70, status="exception"),
            dac.Progress(type="circle", percent=100),
        ],
        wrap=True,
        gap="large",
    )


def small_line():
    return dac.Flex(
        [
            dac.Progress(percent=30, size="small"),
            dac.Progress(percent=50, size="small", status="active"),
            dac.Progress(percent=70, size="small", status="exception"),
            dac.Progress(percent=100, size="small"),
        ],
        vertical=True,
        gap="small",
    )


def responsive_circle():
    return dac.Flex(
        [
            dac.Progress(type="circle", percent=75, size=20),
            dac.Progress(type="circle", percent=75, size=40),
            dac.Progress(type="circle", percent=75, size=80),
            dac.Progress(type="circle", percent=75, size=120),
        ],
        wrap=True,
        gap="large",
        align="center",
    )


def small_circle():
    return dac.Flex(
        [
            dac.Progress(type="circle", percent=30, size=80),
            dac.Progress(type="circle", percent=70, size=80, status="exception"),
            dac.Progress(type="circle", percent=100, size=80),
        ],
        wrap=True,
        gap="large",
    )


def dynamic():
    minus_aria: dict[str, Any] = {"aria-label": "减少进度"}
    plus_aria: dict[str, Any] = {"aria-label": "增加进度"}
    return dac.Flex(
        [
            dac.Progress(id="progress-dynamic-line", percent=0),
            dac.Progress(id="progress-dynamic-circle", type="circle", percent=0),
            dac.Flex(
                [
                    dac.Button(
                        dac.Icon(icon="minus-outlined"),
                        id="progress-dynamic-minus",
                        shape="circle",
                        **minus_aria,
                    ),
                    dac.Button(
                        dac.Icon(icon="plus-outlined"),
                        id="progress-dynamic-plus",
                        shape="circle",
                        **plus_aria,
                    ),
                ],
                gap="small",
            ),
            dac.Text("percent=0, status=normal", id="progress-dynamic-state", code=True),
        ],
        vertical=True,
        gap="large",
    )


def custom_format():
    return dac.Flex(
        [
            dac.Progress(type="circle", percent=75, format={"function": "progress.daysFormat"}),
            dac.Progress(type="circle", percent=100, format={"function": "progress.doneFormat"}),
        ],
        wrap=True,
        gap="large",
    )


def dashboard():
    return dac.Flex(
        [
            dac.Progress(type="dashboard", percent=75),
            dac.Progress(type="dashboard", percent=75, gapPlacement="start"),
            dac.Progress(type="dashboard", percent=75, gapPlacement="end"),
        ],
        wrap=True,
        gap="large",
    )


def success_segment():
    return dac.Flex(
        [
            dac.Progress(percent=60, success={"percent": 30}),
            dac.Progress(percent=60, success={"percent": 30}, type="circle"),
            dac.Progress(percent=60, success={"percent": 30}, type="dashboard"),
        ],
        vertical=True,
        gap="large",
    )


def linecap():
    return dac.Flex(
        [
            dac.Progress(percent=75, strokeLinecap="round"),
            dac.Progress(percent=75, strokeLinecap="butt"),
            dac.Progress(percent=75, strokeLinecap="square"),
        ],
        vertical=True,
        gap="small",
    )


def gradient():
    return dac.Flex(
        [
            dac.Progress(
                percent=99.9,
                strokeColor={"0%": "#108ee9", "100%": "#87d068"},
            ),
            dac.Progress(
                percent=50,
                status="active",
                strokeColor={"from": "#108ee9", "to": "#87d068", "direction": "to right"},
            ),
            dac.Progress(
                type="circle",
                percent=90,
                strokeColor={"0%": "#108ee9", "100%": "#87d068"},
            ),
            dac.Progress(
                type="dashboard",
                percent=93,
                strokeColor={"0%": "#108ee9", "100%": "#87d068"},
            ),
        ],
        vertical=True,
        gap="large",
    )


def line_steps():
    return dac.Flex(
        [
            dac.Progress(percent=50, steps=3),
            dac.Progress(
                percent=50,
                steps=5,
                strokeColor=["#1677ff", "#52c41a", "#faad14", "#ff4d4f", "#722ed1"],
            ),
            dac.Progress(
                percent=50,
                steps=5,
                rounding={"function": "progress.floorRounding"},
            ),
        ],
        vertical=True,
        gap="large",
    )


def circle_steps():
    return dac.Flex(
        [
            dac.Progress(
                type="circle",
                percent=50,
                steps={"count": 8, "gap": 4},
                strokeColor="#1677ff",
            ),
            dac.Progress(
                type="circle",
                percent=50,
                steps={"count": 8, "gap": 2},
                strokeColor={"0%": "#108ee9", "100%": "#87d068"},
            ),
        ],
        wrap=True,
        gap="large",
    )


def sizes():
    return dac.Flex(
        [
            dac.Progress(percent=50, size="small"),
            dac.Progress(percent=50, size="medium"),
            dac.Progress(percent=50, size=[300, 20]),
            dac.Progress(type="circle", percent=50, size=80),
            dac.Progress(type="circle", percent=50, size=120),
            dac.Progress(type="dashboard", percent=50, size=120),
        ],
        vertical=True,
        gap="large",
    )


def percent_position():
    return dac.Flex(
        [
            dac.Progress(
                percent=10,
                percentPosition={"align": "start", "type": "inner"},
                size=[300, 20],
            ),
            dac.Progress(
                percent=60,
                percentPosition={"align": "center", "type": "inner"},
                size=[300, 20],
                strokeColor="#52c41a",
            ),
            dac.Progress(
                percent=80,
                percentPosition={"align": "end", "type": "outer"},
                size=[300, 20],
            ),
        ],
        vertical=True,
        gap="large",
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Progress(
                percent=68,
                classNames={
                    "root": "rounded border border-dashed border-[var(--ant-color-border)] p-4",
                    "indicator": "font-semibold",
                },
                styles={"track": {"filter": "saturate(1.25)"}},
            ),
            dac.Progress(
                percent=82,
                status="active",
                styles={"function": "progress.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="large",
    )


PROGRESS_FORMAT_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.progress = dacfuncs.progress || {};

dacfuncs.progress.daysFormat = function (percent) {
    return percent + " Days";
};

dacfuncs.progress.doneFormat = function () {
    return "Done";
};"""

PROGRESS_ROUNDING_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.progress = dacfuncs.progress || {};

dacfuncs.progress.floorRounding = function (step) {
    return Math.floor(step);
};"""

PROGRESS_SEMANTIC_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.progress = dacfuncs.progress || {};

dacfuncs.progress.semanticStyles = function (info) {
    var active = info && info.props && info.props.status === "active";
    return {
        root: {
            border: "1px solid var(--ant-color-primary-border)",
            borderRadius: "var(--ant-border-radius)",
            padding: 16
        },
        track: {
            boxShadow: active ? "0 0 0 2px var(--ant-color-primary-bg)" : "none"
        },
        indicator: {
            color: "var(--ant-color-text)"
        }
    };
};"""

PROGRESS_CALLBACK = """@app.callback(
    Output("progress-dynamic-line", "percent"),
    Output("progress-dynamic-line", "status"),
    Output("progress-dynamic-circle", "percent"),
    Output("progress-dynamic-circle", "status"),
    Output("progress-dynamic-state", "children"),
    Input("progress-dynamic-minus", "n_clicks"),
    Input("progress-dynamic-plus", "n_clicks"),
    State("progress-dynamic-line", "percent"),
    prevent_initial_call=True,
)
def update_progress(_, __, percent):
    step = 10 if ctx.triggered_id == "progress-dynamic-plus" else -10
    next_percent = max(0, min(100, (percent or 0) + step))
    status = "success" if next_percent == 100 else "normal"
    state = f"percent={next_percent}, status={status}"
    return next_percent, status, next_percent, status, state
"""

DEMOS = (
    DemoSpec("progress-basic", "progress", "进度条", "标准的进度条", basic),
    DemoSpec("progress-circle", "progress", "进度圈", "圈形进度条", circle),
    DemoSpec("progress-small-line", "progress", "小型进度条", "适合放在较狭窄的区域内", small_line),
    DemoSpec("progress-responsive-circle", "progress", "响应式进度圈", "不同尺寸下自动调整信息显示", responsive_circle),
    DemoSpec("progress-small-circle", "progress", "小型进度圈", "小一号的圈形进度", small_circle),
    DemoSpec(
        "progress-dynamic",
        "progress",
        "动态展示",
        "通过 Dash 回调同步条形和圈形进度",
        dynamic,
        python_callback=PROGRESS_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "progress-format",
        "progress",
        "自定义文字格式",
        "使用命名浏览器函数指定显示内容",
        custom_format,
        javascript=PROGRESS_FORMAT_JS,
    ),
    DemoSpec("progress-dashboard", "progress", "仪表盘", "使用 dashboard 类型展示仪表盘进度", dashboard),
    DemoSpec("progress-success", "progress", "分段进度条", "同时展示已成功和当前进度", success_segment),
    DemoSpec("progress-linecap", "progress", "边缘形状", "设置进度条边缘形状", linecap),
    DemoSpec(
        "progress-gradient",
        "progress",
        "自定义进度条渐变色",
        "条形、圈形和仪表盘支持渐变色",
        gradient,
    ),
    DemoSpec(
        "progress-line-steps",
        "progress",
        "步骤进度条",
        "使用 steps 分段展示进度",
        line_steps,
        javascript=PROGRESS_ROUNDING_JS,
    ),
    DemoSpec("progress-circle-steps", "progress", "步骤进度圈", "配置圆形进度条的步数和间隔", circle_steps),
    DemoSpec("progress-size", "progress", "尺寸", "使用预设或自定义尺寸", sizes),
    DemoSpec(
        "progress-percent-position",
        "progress",
        "改变进度数值位置",
        "使用 percentPosition 调整数值位置",
        percent_position,
    ),
    DemoSpec(
        "progress-style-class",
        "progress",
        "自定义语义结构的样式和类",
        "通过 classNames 和 styles 定制语义结构",
        semantic_style,
        javascript=PROGRESS_SEMANTIC_JS,
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("progress-dynamic-line", "percent"),
        Output("progress-dynamic-line", "status"),
        Output("progress-dynamic-circle", "percent"),
        Output("progress-dynamic-circle", "status"),
        Output("progress-dynamic-state", "children"),
        prevent_initial_call=True,
        inputs={
            "_": Input("progress-dynamic-minus", "n_clicks"),
            "__": Input("progress-dynamic-plus", "n_clicks"),
            "percent": State("progress-dynamic-line", "percent"),
        },
    )
    def update_progress(_, __, percent):
        step = 10 if ctx.triggered_id == "progress-dynamic-plus" else -10
        next_percent = max(0, min(100, (percent or 0) + step))
        status = "success" if next_percent == 100 else "normal"
        state = f"percent={next_percent}, status={status}"
        return next_percent, status, next_percent, status, state
