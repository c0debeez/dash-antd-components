from __future__ import annotations

from datetime import time
from typing import Literal

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec

DEFAULT_TIME = "12:08:23"
DEFAULT_RANGE = ["12:08:23", "18:30:00"]


def basic():
    return dac.TimePicker(defaultOpenValue="00:00:00")


def controlled():
    return dac.Flex(
        [
            dac.TimePicker(id="time-picker-controlled", value="12:08:23", allowClear=True),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "value='12:08:23'",
                            id="time-picker-controlled-output",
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
        gap="small",
        align="start",
    )


def sizes():
    return dac.Space(
        [
            dac.TimePicker(defaultValue=DEFAULT_TIME, size="large"),
            dac.TimePicker(defaultValue=DEFAULT_TIME),
            dac.TimePicker(defaultValue=DEFAULT_TIME, size="small"),
        ],
        wrap=True,
    )


def need_confirm():
    return dac.TimePicker(needConfirm=True)


def disabled():
    return dac.TimePicker(defaultValue=DEFAULT_TIME, disabled=True)


def hour_minute():
    return dac.TimePicker(defaultValue="12:08", format="HH:mm")


def interval_options():
    return dac.TimePicker(hourStep=1, minuteStep=15, secondStep=10)


def extra_footer():
    return dac.TimePicker(renderExtraFooter=html.Span("额外的页脚内容"))


def twelve_hours():
    return dac.Space(
        [
            dac.TimePicker(use12Hours=True),
            dac.TimePicker(use12Hours=True, format="h:mm:ss A"),
            dac.TimePicker(use12Hours=True, format="h:mm a"),
        ],
        wrap=True,
    )


def change_on_scroll():
    return dac.TimePicker(changeOnScroll=True, needConfirm=False)


def range_picker():
    return dac.TimeRangePicker(defaultValue=DEFAULT_RANGE, format="HH:mm:ss")


def presets():
    return dac.Space(
        [
            dac.TimePicker(
                presets=[
                    {"label": "午休开始", "value": time(12)},
                    {"label": "下班时间", "value": time(18)},
                ]
            ),
            dac.TimeRangePicker(
                presets=[
                    {
                        "label": html.Span("工作时间", className="font-medium"),
                        "value": [time(9), time(18)],
                    },
                    {
                        "label": "午休时间",
                        "value": [time(12), time(13, 30)],
                    },
                ]
            ),
        ],
        vertical=True,
        size=12,
    )


def variants():
    variants_: tuple[Literal["outlined", "filled", "borderless", "underlined"], ...] = (
        "outlined",
        "filled",
        "borderless",
        "underlined",
    )
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.TimePicker(variant=variant, placeholder=variant.title()),
                    dac.TimeRangePicker(
                        variant=variant,
                        placeholder=[f"{variant.title()} 开始", f"{variant.title()} 结束"],
                    ),
                ],
                gap="small",
                wrap=True,
            )
            for variant in variants_
        ],
        vertical=True,
        gap="small",
    )


def status():
    return dac.Space(
        [
            dac.TimePicker(status="error"),
            dac.TimePicker(status="warning"),
            dac.TimeRangePicker(status="error"),
            dac.TimeRangePicker(status="warning"),
        ],
        vertical=True,
    )


def prefix_suffix():
    smile = dac.Icon(icon="smile-outlined")
    return dac.Space(
        [
            dac.TimePicker(suffixIcon=smile, defaultOpenValue="00:00:00"),
            dac.TimePicker(prefix=smile),
            dac.TimeRangePicker(prefix=smile),
        ],
        vertical=True,
        size=12,
    )


def semantic_style():
    return dac.Flex(
        [
            dac.TimePicker(
                classNames={"root": "w-[150px]"},
                styles={"root": {"borderColor": "var(--ant-color-border)"}},
                placeholder="对象",
            ),
            dac.TimePicker(
                classNames={"function": "timePicker.semanticClassNames"},
                styles={"function": "timePicker.semanticStyles"},
                placeholder="函数",
                size="large",
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def dash_state():
    return dac.Flex(
        [
            dac.TimePicker(
                id="time-picker-state",
                value=DEFAULT_TIME,
                persistence=True,
                persisted_props=["value"],
                persistence_type="local",
                open=False,
                allowClear=True,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "value='12:08:23'\nopen=False\nn_changes=0\nn_clears=0",
                            id="time-picker-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                            theme="system",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
            dac.TimeRangePicker(
                id="time-range-picker-state",
                value=DEFAULT_RANGE,
                persistence=True,
                persisted_props=["value"],
                persistence_type="local",
                open=False,
                allowClear=True,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "value=['12:08:23', '18:30:00']\nopen=False\nn_changes=0\nn_clears=0",
                            id="time-range-picker-state-output",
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
    )


TIME_PICKER_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.timePicker = dacfuncs.timePicker || {};

dacfuncs.timePicker.semanticClassNames = () => ({
    root: "w-[150px]"
});

dacfuncs.timePicker.semanticStyles = info => {
    if (!info || !info.props || info.props.size !== "large") return {};
    return {
        root: { borderColor: "var(--ant-purple-6)" },
        suffix: { color: "var(--ant-purple-6)" },
        popup: {
            container: {
                border: "1px solid var(--ant-purple-6)",
                borderRadius: 8
            }
        }
    };
};
"""

CONTROLLED_CALLBACK = """
@app.callback(
    Output("time-picker-controlled-output", "code"),
    Input("time-picker-controlled", "value"),
)
def show_controlled_time(value):
    return f"value={value!r}"
"""

STATE_CALLBACK = """
@app.callback(
    Output("time-picker-state-output", "code"),
    Input("time-picker-state", "value"),
    Input("time-picker-state", "open"),
    Input("time-picker-state", "value"),
    Input("time-picker-state", "value"),
)
def show_time_picker_state(value, open_, value, value):
    return (
        f"value={value!r}\\nopen={open_!r}\\n"
        f"value={value}\\nn_clears={value}"
    )


@app.callback(
    Output("time-range-picker-state-output", "code"),
    Input("time-range-picker-state", "value"),
    Input("time-range-picker-state", "open"),
    Input("time-range-picker-state", "value"),
    Input("time-range-picker-state", "value"),
)
def show_time_range_picker_state(value, open_, value, value):
    return (
        f"value={value!r}\\nopen={open_!r}\\n"
        f"value={value}\\nn_clears={value}"
    )
"""

DEMOS = (
    DemoSpec("time-picker-basic", "time-picker", "基本", "点击输入框，在弹出的面板中选择或输入时间。", basic),
    DemoSpec(
        "time-picker-controlled",
        "time-picker",
        "受控模式",
        "value 由 Dash 属性控制，并可直接作为回调输入。",
        controlled,
        python_callback=CONTROLLED_CALLBACK,
    ),
    DemoSpec("time-picker-size", "time-picker", "三种大小", "提供大、默认和小三种尺寸。", sizes),
    DemoSpec("time-picker-confirm", "time-picker", "选择确认", "通过 needConfirm 要求用户显式确认选择。", need_confirm),
    DemoSpec("time-picker-disabled", "time-picker", "禁用", "禁用状态的时间选择器。", disabled),
    DemoSpec("time-picker-hour-minute", "time-picker", "时分选择", "省略 format 中的秒后，面板也会隐藏秒列。", hour_minute),
    DemoSpec(
        "time-picker-interval",
        "time-picker",
        "步长选项",
        "通过 hourStep、minuteStep 和 secondStep 设置候选项间隔。",
        interval_options,
    ),
    DemoSpec(
        "time-picker-footer",
        "time-picker",
        "额外的页脚",
        "通过 ReactNode 直接为面板底部渲染附加内容。",
        extra_footer,
    ),
    DemoSpec("time-picker-12-hours", "time-picker", "12 小时制", "通过 use12Hours 使用 12 小时制。", twelve_hours),
    DemoSpec(
        "time-picker-scroll",
        "time-picker",
        "滚动即改变",
        "changeOnScroll 会在滚动时间列时直接提交选择。",
        change_on_scroll,
    ),
    DemoSpec("time-picker-range", "time-picker", "时间范围选择", "使用 TimeRangePicker 选择起止时间。", range_picker),
    DemoSpec(
        "time-picker-presets",
        "time-picker",
        "预设时间",
        "presets 支持 Python time 对象和 Dash 子组件标签。",
        presets,
    ),
    DemoSpec(
        "time-picker-variant",
        "time-picker",
        "形态变体",
        "支持 outlined、filled、borderless 和 underlined。",
        variants,
        wide=True,
    ),
    DemoSpec("time-picker-status", "time-picker", "自定义状态", "使用 error 或 warning 校验状态。", status),
    DemoSpec("time-picker-prefix-suffix", "time-picker", "前缀和后缀", "通过 prefix 和 suffixIcon 自定义图标。", prefix_suffix),
    DemoSpec(
        "time-picker-style-class",
        "time-picker",
        "自定义语义结构的样式和类",
        "classNames 和 styles 支持对象或命名浏览器函数。",
        semantic_style,
        javascript=TIME_PICKER_JS,
    ),
    DemoSpec(
        "time-picker-dash-state",
        "time-picker",
        "Dash 状态回调",
        "value 表示选中时间，open 表示弹层状态，变化和清除事件使用独立计数器。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
        wide=True,
    ),
)


def register_callbacks(app):
    @app.callback(Output("time-picker-controlled-output", "code"), Input("time-picker-controlled", "value"))
    def show_controlled_time(value):
        return f"value={value!r}"

    @app.callback(
        Output("time-picker-state-output", "code"),
        inputs={
            "value": Input("time-picker-state", "value"),
            "open_": Input("time-picker-state", "open"),
            "value_2": Input("time-picker-state", "value"),
            "value_3": Input("time-picker-state", "value"),
        },
    )
    def show_time_picker_state(value, open_, value_2, value_3):
        return f"value={value!r}\nopen={open_!r}\nn_changes={value}\nn_clears={value}"

    @app.callback(
        Output("time-range-picker-state-output", "code"),
        inputs={
            "value": Input("time-range-picker-state", "value"),
            "open_": Input("time-range-picker-state", "open"),
            "value_2": Input("time-range-picker-state", "value"),
            "value_3": Input("time-range-picker-state", "value"),
        },
    )
    def show_time_range_picker_state(value, open_, value_2, value_3):
        return f"value={value!r}\nopen={open_!r}\nn_changes={value}\nn_clears={value}"
