from __future__ import annotations

from dash import Input, Output, ctx, html

import dash_antd_components as dac

from ..spec import DemoSpec

SLIDER_MARKS = {
    0: "0°C",
    26: "26°C",
    37: "37°C",
    100: {"style": {"color": "#f50"}, "label": html.Strong("100°C")},
}


def basic():
    return dac.Flex(
        [
            dac.Slider(id="slider-basic-single", defaultValue=30),
            dac.Slider(id="slider-basic-range", range=True, defaultValue=[20, 50]),
            dac.Flex(
                [
                    html.Span("禁用："),
                    dac.Switch(id="slider-basic-disabled", size="small", checked=False),
                ],
                align="center",
                gap="small",
            ),
        ],
        vertical=True,
        gap="medium",
        style={"width": "100%"},
    )


def input_number():
    return dac.Flex(
        [
            dac.Row(
                [
                    dac.Col(
                        dac.Slider(id="slider-integer", min=1, max=20, value=1),
                        span=12,
                    ),
                    dac.Col(
                        dac.InputNumber(
                            id="slider-integer-input",
                            min=1,
                            max=20,
                            value=1,
                            style={"marginInline": 16},
                        ),
                        span=4,
                    ),
                ]
            ),
            dac.Row(
                [
                    dac.Col(
                        dac.Slider(
                            id="slider-decimal",
                            min=0,
                            max=1,
                            step=0.01,
                            value=0,
                        ),
                        span=12,
                    ),
                    dac.Col(
                        dac.InputNumber(
                            id="slider-decimal-input",
                            min=0,
                            max=1,
                            step=0.01,
                            value=0,
                            style={"marginInline": 16},
                        ),
                        span=4,
                    ),
                ]
            ),
        ],
        vertical=True,
        gap="medium",
        style={"width": "100%"},
    )


def icon_slider():
    return dac.Flex(
        [
            dac.Icon(
                id="slider-icon-low",
                icon="frown-outlined",
                style={"color": "var(--ant-color-primary)", "fontSize": 18},
            ),
            dac.Slider(
                id="slider-icon-control",
                min=0,
                max=20,
                value=0,
                style={"flex": 1},
            ),
            dac.Icon(
                id="slider-icon-high",
                icon="smile-outlined",
                style={"color": "var(--ant-color-text-quaternary)", "fontSize": 18},
            ),
        ],
        align="center",
        gap="small",
        style={"width": "100%"},
    )


def tooltip_formatter():
    return dac.Flex(
        [
            dac.Slider(
                defaultValue=30,
                tooltip={"formatter": {"function": "slider.percentFormatter"}},
            ),
            dac.Slider(defaultValue=30, tooltip={"formatter": None}),
        ],
        vertical=True,
        gap="medium",
        style={"width": "100%"},
    )


def events():
    return dac.Flex(
        [
            dac.Slider(
                id="slider-events",
                value=30,
                persistence=True,
                persisted_props=["value"],
                persistence_type="local",
                completeValue=30,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "value=30\ncompleteValue=30\nn_changes=0\nn_change_completes=0",
                            id="slider-events-output",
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
        style={"width": "100%"},
    )


def marks():
    slider_style = {"marginBottom": 48}
    return dac.Flex(
        [
            html.H4("included=true", className="mb-4"),
            dac.Slider(marks=SLIDER_MARKS, defaultValue=37, style=slider_style),
            dac.Slider(range=True, marks=SLIDER_MARKS, defaultValue=[26, 37], style=slider_style),
            html.H4("included=false", className="mb-4"),
            dac.Slider(marks=SLIDER_MARKS, included=False, defaultValue=37, style=slider_style),
            html.H4("marks & step", className="mb-4"),
            dac.Slider(marks=SLIDER_MARKS, step=10, defaultValue=37, style=slider_style),
            html.H4("step=null", className="mb-4"),
            dac.Slider(marks=SLIDER_MARKS, step=None, defaultValue=37, style=slider_style),
        ],
        vertical=True,
        style={"width": "100%"},
    )


def vertical():
    vertical_style = {"display": "inline-block", "height": 300, "marginInlineStart": 70}
    return html.Div(
        [
            html.Div(dac.Slider(vertical=True, defaultValue=30), style=vertical_style),
            html.Div(
                dac.Slider(vertical=True, range=True, step=10, defaultValue=[20, 50]),
                style=vertical_style,
            ),
            html.Div(
                dac.Slider(vertical=True, range=True, marks=SLIDER_MARKS, defaultValue=[26, 37]),
                style=vertical_style,
            ),
        ]
    )


def show_tooltip():
    return dac.Slider(defaultValue=30, tooltip={"open": True}, style={"width": "100%"})


def reverse():
    return dac.Flex(
        [
            dac.Slider(id="slider-reverse-single", defaultValue=30, reverse=True),
            dac.Slider(id="slider-reverse-range", range=True, defaultValue=[20, 50], reverse=True),
            dac.Flex(
                [
                    html.Span("反向："),
                    dac.Switch(id="slider-reverse-switch", size="small", checked=True),
                ],
                align="center",
                gap="small",
            ),
        ],
        vertical=True,
        gap="medium",
        style={"width": "100%"},
    )


def draggable_track():
    return dac.Slider(
        range={"draggableTrack": True},
        defaultValue=[20, 50],
        style={"width": "100%"},
    )


def multiple():
    return dac.Slider(
        range=True,
        defaultValue=[0, 10, 20],
        styles={
            "track": {"background": "transparent"},
            "tracks": {"background": "linear-gradient(to right, rgb(135, 208, 104), rgb(255, 204, 199))"},
        },
        style={"width": "100%"},
    )


def editable():
    return dac.Slider(
        range={"editable": True, "minCount": 1, "maxCount": 5},
        defaultValue=[20, 80],
        style={"width": "100%"},
    )


def disabled_handles():
    labels = ["禁用手柄 1", "禁用手柄 2", "禁用手柄 3"]
    return dac.Flex(
        [
            dac.Slider(
                id="slider-disabled-handles",
                range={"draggableTrack": True, "minCount": 2, "maxCount": 5},
                value=[20, 50, 80],
                disabled=[False, False, False],
            ),
            dac.CheckboxGroup(
                id="slider-disabled-handles-control",
                options=[{"label": label, "value": index} for index, label in enumerate(labels)],
                value=[],
            ),
        ],
        vertical=True,
        gap="medium",
        style={"width": "100%"},
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Slider(
                defaultValue=30,
                classNames={"root": "w-[300px]"},
                styles={
                    "track": {"backgroundImage": "linear-gradient(90deg, #91caff, #1677ff)"},
                    "handle": {
                        "borderColor": "#1677ff",
                        "boxShadow": "0 2px 8px #1677ff",
                    },
                },
            ),
            dac.Slider(
                defaultValue=30,
                vertical=True,
                reverse=True,
                classNames={"handle": "slider-semantic-handle"},
                styles={"function": "slider.verticalStyles"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


SLIDER_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.slider = dacfuncs.slider || {};

dacfuncs.slider.percentFormatter = function (value) {
    return value == null ? "" : value + "%";
};

dacfuncs.slider.verticalStyles = function (info) {
    var props = info && info.props || {};
    if (!props.vertical && props.orientation !== "vertical") {
        return {};
    }
    return {
        root: { height: 300 },
        track: { backgroundImage: "linear-gradient(180deg, #722cc0, #722ed1)" },
        handle: { borderColor: "#722ed1", boxShadow: "0 2px 8px #722ed1" }
    };
};
"""

BASIC_CALLBACK = """
@app.callback(
    Output("slider-basic-single", "disabled"),
    Output("slider-basic-range", "disabled"),
    Input("slider-basic-disabled", "checked"),
)
def toggle_slider_disabled(disabled):
    return disabled, disabled
"""

INPUT_NUMBER_CALLBACK = """
@app.callback(
    Output("slider-integer", "value"),
    Output("slider-integer-input", "value"),
    Input("slider-integer", "value"),
    Input("slider-integer-input", "value"),
)
def synchronize_integer_slider(slider_value, input_value):
    value = input_value if ctx.triggered_id == "slider-integer-input" else slider_value
    return value, value


@app.callback(
    Output("slider-decimal", "value"),
    Output("slider-decimal-input", "value"),
    Input("slider-decimal", "value"),
    Input("slider-decimal-input", "value"),
)
def synchronize_decimal_slider(slider_value, input_value):
    value = input_value if ctx.triggered_id == "slider-decimal-input" else slider_value
    return value, value
"""

ICON_CALLBACK = """
@app.callback(
    Output("slider-icon-low", "style"),
    Output("slider-icon-high", "style"),
    Input("slider-icon-control", "value"),
)
def update_slider_icons(value):
    low_color = "var(--ant-color-primary)" if (value or 0) < 10 else "var(--ant-color-text-quaternary)"
    high_color = "var(--ant-color-primary)" if (value or 0) >= 10 else "var(--ant-color-text-quaternary)"
    return {"color": low_color, "fontSize": 18}, {"color": high_color, "fontSize": 18}
"""

EVENT_CALLBACK = """
@app.callback(
    Output("slider-events-output", "code"),
    Input("slider-events", "value"),
    Input("slider-events", "completeValue"),
    Input("slider-events", "value"),
    Input("slider-events", "completeValue"),
)
def show_slider_events(value, complete_value, value, completeValue):
    return (
        f"value={value!r}\\n"
        f"completeValue={complete_value!r}\\n"
        f"value={value}\\n"
        f"completeValue={completeValue}"
    )
"""

REVERSE_CALLBACK = """
@app.callback(
    Output("slider-reverse-single", "reverse"),
    Output("slider-reverse-range", "reverse"),
    Input("slider-reverse-switch", "checked"),
)
def toggle_slider_reverse(reverse):
    return reverse, reverse
"""

DISABLED_HANDLES_CALLBACK = """
@app.callback(
    Output("slider-disabled-handles", "disabled"),
    Input("slider-disabled-handles-control", "value"),
)
def disable_slider_handles(disabled_indexes):
    disabled = set(disabled_indexes or [])
    return [index in disabled for index in range(3)]
"""

DEMOS = (
    DemoSpec(
        "slider-basic",
        "slider",
        "基本",
        "基础滑动条、范围滑动条和禁用状态",
        basic,
        python_callback=BASIC_CALLBACK,
    ),
    DemoSpec(
        "slider-input-number",
        "slider",
        "带输入框的滑块",
        "与数字输入框双向同步整数和小数值",
        input_number,
        python_callback=INPUT_NUMBER_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "slider-icon",
        "slider",
        "带 icon 的滑块",
        "使用图标表达当前值所在的范围",
        icon_slider,
        python_callback=ICON_CALLBACK,
    ),
    DemoSpec(
        "slider-tooltip-formatter",
        "slider",
        "自定义提示",
        "通过命名浏览器函数格式化或隐藏 Tooltip",
        tooltip_formatter,
        javascript=SLIDER_JS,
    ),
    DemoSpec(
        "slider-event",
        "slider",
        "事件",
        "区分连续值变化和拖动完成事件",
        events,
        python_callback=EVENT_CALLBACK,
        source="dash",
    ),
    DemoSpec("slider-mark", "slider", "带标签的滑块", "使用 marks 标注分段式滑块", marks, wide=True),
    DemoSpec("slider-vertical", "slider", "垂直", "垂直方向的单值、范围和刻度滑块", vertical),
    DemoSpec(
        "slider-show-tooltip",
        "slider",
        "控制 Tooltip 的显示",
        "将 tooltip.open 设为 true 使提示始终显示",
        show_tooltip,
    ),
    DemoSpec(
        "slider-reverse",
        "slider",
        "反向",
        "通过 reverse 切换滑动条方向",
        reverse,
        python_callback=REVERSE_CALLBACK,
    ),
    DemoSpec(
        "slider-draggable-track",
        "slider",
        "范围可拖拽",
        "通过 range.draggableTrack 拖动整个选中范围",
        draggable_track,
    ),
    DemoSpec("slider-multiple", "slider", "多点组合", "在范围模式中组合多个控制点", multiple),
    DemoSpec(
        "slider-editable",
        "slider",
        "动态增减节点",
        "点击添加节点，拖出或使用键盘删除节点",
        editable,
    ),
    DemoSpec(
        "slider-disabled-handles",
        "slider",
        "禁用指定滑块",
        "单独禁用范围模式中的指定手柄",
        disabled_handles,
        python_callback=DISABLED_HANDLES_CALLBACK,
    ),
    DemoSpec(
        "slider-style-class",
        "slider",
        "自定义语义结构的样式和类",
        "通过 classNames 和 styles 对象或函数定制语义结构",
        semantic_style,
        javascript=SLIDER_JS,
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("slider-basic-single", "disabled"),
        Output("slider-basic-range", "disabled"),
        Input("slider-basic-disabled", "checked"),
    )
    def toggle_slider_disabled(disabled):
        return disabled, disabled

    @app.callback(
        Output("slider-integer", "value"),
        Output("slider-integer-input", "value"),
        Input("slider-integer", "value"),
        Input("slider-integer-input", "value"),
    )
    def synchronize_integer_slider(slider_value, input_value):
        value = input_value if ctx.triggered_id == "slider-integer-input" else slider_value
        return value, value

    @app.callback(
        Output("slider-decimal", "value"),
        Output("slider-decimal-input", "value"),
        Input("slider-decimal", "value"),
        Input("slider-decimal-input", "value"),
    )
    def synchronize_decimal_slider(slider_value, input_value):
        value = input_value if ctx.triggered_id == "slider-decimal-input" else slider_value
        return value, value

    @app.callback(
        Output("slider-icon-low", "style"),
        Output("slider-icon-high", "style"),
        Input("slider-icon-control", "value"),
    )
    def update_slider_icons(value):
        low_color = "var(--ant-color-primary)" if (value or 0) < 10 else "var(--ant-color-text-quaternary)"
        high_color = "var(--ant-color-primary)" if (value or 0) >= 10 else "var(--ant-color-text-quaternary)"
        return {"color": low_color, "fontSize": 18}, {
            "color": high_color,
            "fontSize": 18,
        }

    @app.callback(
        Output("slider-events-output", "code"),
        inputs={
            "value": Input("slider-events", "value"),
            "complete_value": Input("slider-events", "completeValue"),
            "value_2": Input("slider-events", "value"),
            "completeValue": Input("slider-events", "completeValue"),
        },
    )
    def show_slider_events(value, complete_value, value_2, completeValue):
        return f"value={value!r}\ncompleteValue={complete_value!r}\nn_changes={value}\nn_change_completes={completeValue}"

    @app.callback(
        Output("slider-reverse-single", "reverse"),
        Output("slider-reverse-range", "reverse"),
        Input("slider-reverse-switch", "checked"),
    )
    def toggle_slider_reverse(reverse):
        return reverse, reverse

    @app.callback(
        Output("slider-disabled-handles", "disabled"),
        Input("slider-disabled-handles-control", "value"),
    )
    def disable_slider_handles(disabled_indexes):
        disabled = set(disabled_indexes or [])
        return [index in disabled for index in range(3)]
