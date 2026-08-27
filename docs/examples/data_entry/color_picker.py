from __future__ import annotations

from dash import Input, Output, State, html

import dash_antd_components as dac

from ..spec import DemoSpec

DEFAULT_COLOR = "#1677ff"
DEFAULT_GRADIENT = [
    {"color": "rgb(16, 142, 233)", "percent": 0},
    {"color": "rgb(135, 208, 104)", "percent": 100},
]
PRESETS = [
    {
        "label": "推荐",
        "colors": [
            "#F5222D",
            "#FA8C16",
            "#FADB14",
            "#8BBB11",
            "#52C41A",
            "#13A8A8",
            "#1677FF",
            "#2F54EB",
            "#722ED1",
            "#EB2F96",
        ],
    },
    {
        "label": "最近使用",
        "defaultOpen": False,
        "colors": [
            "#ffccc7",
            "#ffd8bf",
            "#fff1b8",
            "#d9f7be",
            "#b5f5ec",
            "#bae0ff",
            "#d6e4ff",
            "#efdbff",
            "#ffd6e7",
        ],
    },
]
PANEL_PRESETS = [
    {
        "label": "primary",
        "key": "primary",
        "colors": [
            "#e6f4ff",
            "#bae0ff",
            "#91caff",
            "#69b1ff",
            "#4096ff",
            "#1677ff",
            "#0958d9",
            "#003eb3",
            "#002c8c",
            "#001d66",
        ],
    },
    {
        "label": "red",
        "key": "red",
        "colors": [
            "#fff1f0",
            "#ffccc7",
            "#ffa39e",
            "#ff7875",
            "#ff4d4f",
            "#f5222d",
            "#cf1322",
            "#a8071a",
            "#820014",
            "#5c0011",
        ],
    },
    {
        "label": "green",
        "key": "green",
        "colors": [
            "#f6ffed",
            "#d9f7be",
            "#b7eb8f",
            "#95de64",
            "#73d13d",
            "#52c41a",
            "#389e0d",
            "#237804",
            "#135200",
            "#092b00",
        ],
    },
    {
        "label": "cyan",
        "key": "cyan",
        "colors": [
            "#e6fffb",
            "#b5f5ec",
            "#87e8de",
            "#5cdbd3",
            "#36cfc9",
            "#13c2c2",
            "#08979c",
            "#006d75",
            "#00474f",
            "#002329",
        ],
    },
]


def basic():
    return dac.ColorPicker(defaultValue=DEFAULT_COLOR)


def controlled():
    return dac.Space(
        [
            dac.ColorPicker(
                id="color-picker-controlled-change",
                value=DEFAULT_COLOR,
            ),
            dac.ColorPicker(
                id="color-picker-controlled-complete",
                value=DEFAULT_COLOR,
                completeValue=DEFAULT_COLOR,
                valueUpdateMode="changeComplete",
            ),
        ]
    )


def size():
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.ColorPicker(defaultValue=DEFAULT_COLOR, size="small"),
                    dac.ColorPicker(defaultValue=DEFAULT_COLOR),
                    dac.ColorPicker(defaultValue=DEFAULT_COLOR, size="large"),
                ],
                align="center",
            ),
            dac.Space(
                [
                    dac.ColorPicker(defaultValue=DEFAULT_COLOR, size="small", showText=True),
                    dac.ColorPicker(defaultValue=DEFAULT_COLOR, showText=True),
                    dac.ColorPicker(defaultValue=DEFAULT_COLOR, size="large", showText=True),
                ],
                align="center",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def line_gradient():
    return dac.Space(
        [
            dac.ColorPicker(
                defaultValue=DEFAULT_GRADIENT,
                allowClear=True,
                mode=["single", "gradient"],
                showText=True,
            ),
            dac.ColorPicker(
                defaultValue=DEFAULT_GRADIENT,
                allowClear=True,
                mode="gradient",
                showText=True,
            ),
        ],
        vertical=True,
    )


def text_render():
    return dac.Space(
        [
            dac.ColorPicker(defaultValue=DEFAULT_COLOR, showText=True),
            dac.ColorPicker(
                defaultValue=DEFAULT_COLOR,
                showText={"function": "colorPicker.customText"},
            ),
        ],
        wrap=True,
    )


def disabled_alpha():
    return dac.ColorPicker(defaultValue=DEFAULT_COLOR, disabledAlpha=True)


def clear():
    return dac.ColorPicker(id="color-picker-clear", value=DEFAULT_COLOR, allowClear=True)


def disabled():
    return dac.Space(
        [
            dac.ColorPicker(defaultValue=DEFAULT_COLOR, disabled=True),
            dac.ColorPicker(defaultValue=DEFAULT_COLOR, disabled=True, showText=True),
        ]
    )


def custom_trigger():
    return dac.Flex(
        [
            dac.ColorPicker(
                dac.Button(
                    "打开颜色选择器",
                    id="color-picker-trigger-button",
                    type="primary",
                    style={"background": DEFAULT_COLOR},
                ),
                id="color-picker-custom-trigger",
                value=DEFAULT_COLOR,
            ),
            html.Code(DEFAULT_COLOR, id="color-picker-trigger-value"),
        ],
        vertical=True,
        gap="small",
        align="start",
    )


def trigger_event():
    return dac.ColorPicker(defaultValue=DEFAULT_COLOR, trigger="hover", showText=True)


def format_demo():
    return dac.Space(
        [
            dac.ColorPicker(defaultValue=DEFAULT_COLOR, defaultFormat="hex", showText=True),
            dac.ColorPicker(defaultValue=DEFAULT_COLOR, defaultFormat="hsb", showText=True),
            dac.ColorPicker(defaultValue=DEFAULT_COLOR, defaultFormat="rgb", showText=True),
        ],
        wrap=True,
    )


def presets():
    return dac.ColorPicker(defaultValue=DEFAULT_COLOR, presets=PRESETS, showText=True)


def panel_render():
    return dac.Space(
        [
            dac.Space(
                [
                    html.Span("添加标题："),
                    dac.ColorPicker(
                        defaultValue=DEFAULT_COLOR,
                        panelRender={"function": "colorPicker.titlePanelRender"},
                    ),
                ]
            ),
            dac.Space(
                [
                    html.Span("横向布局："),
                    dac.ColorPicker(
                        defaultValue=DEFAULT_COLOR,
                        styles={"popupOverlayInner": {"width": 480}},
                        presets=PANEL_PRESETS,
                        panelRender={"function": "colorPicker.horizontalPanelRender"},
                    ),
                ]
            ),
        ],
        vertical=True,
    )


def semantic_style():
    return dac.Flex(
        [
            dac.ColorPicker(
                defaultValue=DEFAULT_COLOR,
                showText=True,
                arrow=False,
                classNames={"root": "color-picker-semantic-root"},
                styles={
                    "root": {
                        "border": "2px dashed var(--ant-color-border)",
                        "borderRadius": 6,
                        "padding": 8,
                    }
                },
            ),
            dac.ColorPicker(
                defaultValue="#fa8c16",
                showText=True,
                classNames={"function": "colorPicker.semanticClassNames"},
                styles={"function": "colorPicker.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def dash_state():
    return dac.Flex(
        [
            dac.ColorPicker(
                id="color-picker-state",
                value=DEFAULT_COLOR,
                format="hex",
                open=False,
                showText=True,
                allowClear=True,
                completeValue=DEFAULT_COLOR,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "value='#1677ff', value=0\n"
                            "completeValue='#1677ff', completeValue=0\n"
                            "format='hex'\nopen=False\nvalue=0",
                            id="color-picker-state-output",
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


COLOR_PICKER_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
var dac = window.dash_antd_components;
dacfuncs.colorPicker = dacfuncs.colorPicker || {};

dacfuncs.colorPicker.customText = function (color) {
    var label = document.documentElement.lang === "en-us" ? "Custom text" : "自定义文本";
    return label + " (" + color.toHexString() + ")";
};

dacfuncs.colorPicker.titlePanelRender = function (panel) {
    return React.createElement(
        dac.Flex,
        { vertical: true, className: "custom-panel" },
        React.createElement(
            dac.Text,
            {
                style: {
                    display: "block",
                    fontSize: 12,
                    color: "var(--ant-color-text)",
                    lineHeight: "20px",
                    marginBottom: 8
                }
            },
            document.documentElement.lang === "en-us" ? "Color Picker" : "颜色选择器"
        ),
        panel
    );
};

dacfuncs.colorPicker.horizontalPanelRender = function (panel, info) {
    var components = info && info.components;
    if (!components || !components.Picker || !components.Presets) {
        return React.createElement(dac.Flex, null, panel);
    }

    return React.createElement(
        dac.Row,
        { justify: "space-between", wrap: false },
        React.createElement(dac.Col, { span: 12 }, React.createElement(components.Presets)),
        React.createElement(dac.Divider, { orientation: "vertical", style: { height: "auto" } }),
        React.createElement(dac.Col, { flex: "auto" }, React.createElement(components.Picker))
    );
};

dacfuncs.colorPicker.semanticClassNames = function (info) {
    return {
        root: info && info.props && info.props.disabled
            ? "opacity-50"
            : "font-semibold"
    };
};

dacfuncs.colorPicker.semanticStyles = function () {
    return {
        root: {
            border: "1px solid var(--ant-color-primary-border)",
            borderRadius: 6,
            padding: 8,
            background: "var(--ant-color-primary-bg)"
        },
        description: {
            color: "var(--ant-color-primary-text)"
        }
    };
};
"""

CONTROLLED_CALLBACK = '''
app.clientside_callback(
    """
    function (_nChanges, value) {
        return value;
    }
    """,
    Output("color-picker-controlled-change", "value"),
    Input("color-picker-controlled-change", "value"),
    State("color-picker-controlled-change", "value"),
    prevent_initial_call=True,
)

@app.callback(
    Output("color-picker-controlled-complete", "value"),
    Input("color-picker-controlled-complete", "completeValue"),
    State("color-picker-controlled-complete", "completeValue"),
    prevent_initial_call=True,
)
def sync_completed_color(_, complete_value):
    return complete_value
'''

CUSTOM_TRIGGER_CALLBACK = """
@app.callback(
    Output("color-picker-trigger-button", "style"),
    Output("color-picker-trigger-value", "children"),
    Input("color-picker-custom-trigger", "value"),
)
def update_color_trigger(value):
    return {"background": value}, value
"""

STATE_CALLBACK = """
@app.callback(
    Output("color-picker-state-output", "code"),
    Input("color-picker-state", "value"),
    Input("color-picker-state", "completeValue"),
    Input("color-picker-state", "format"),
    Input("color-picker-state", "open"),
    Input("color-picker-state", "value"),
    Input("color-picker-state", "completeValue"),
    Input("color-picker-state", "value"),
)
def show_color_picker_state(
    value,
    complete_value,
    format_,
    open_,
    value,
    completeValue,
    value,
):
    return (
        f"value={value!r}, value={value}\\n"
        f"completeValue={complete_value!r}, completeValue={completeValue}\\n"
        f"format={format_!r}\\n"
        f"open={open_!r}\\n"
        f"value={value}"
    )
"""

DEMOS = (
    DemoSpec("color-picker-basic", "color-picker", "基本", "最简单的颜色选择器", basic),
    DemoSpec(
        "color-picker-controlled",
        "color-picker",
        "受控模式",
        "分别通过连续变化和完成选择事件同步受控颜色",
        controlled,
        python_callback=CONTROLLED_CALLBACK,
    ),
    DemoSpec("color-picker-size", "color-picker", "三种大小", "提供 small、medium 和 large 三种尺寸", size),
    DemoSpec(
        "color-picker-line-gradient",
        "color-picker",
        "线性渐变",
        "使用 mode 选择单色或渐变色",
        line_gradient,
    ),
    DemoSpec(
        "color-picker-text-render",
        "color-picker",
        "显示文本",
        "使用 showText 显示颜色或自定义文本",
        text_render,
        javascript=COLOR_PICKER_JS,
    ),
    DemoSpec(
        "color-picker-disabled-alpha",
        "color-picker",
        "禁用透明度",
        "通过 disabledAlpha 禁用透明度选择",
        disabled_alpha,
    ),
    DemoSpec("color-picker-clear", "color-picker", "清除颜色", "使用 allowClear 显示清除按钮", clear),
    DemoSpec("color-picker-disabled", "color-picker", "禁用", "禁用颜色选择器", disabled),
    DemoSpec(
        "color-picker-custom-trigger",
        "color-picker",
        "自定义触发器",
        "通过 children 使用按钮作为触发器",
        custom_trigger,
        python_callback=CUSTOM_TRIGGER_CALLBACK,
    ),
    DemoSpec(
        "color-picker-trigger-event",
        "color-picker",
        "触发方式",
        "将 trigger 设为 hover 后在悬停时打开",
        trigger_event,
    ),
    DemoSpec("color-picker-format", "color-picker", "颜色格式", "支持 HEX、HSB 和 RGB 格式", format_demo),
    DemoSpec("color-picker-presets", "color-picker", "预设颜色", "通过 presets 配置常用颜色分组", presets),
    DemoSpec(
        "color-picker-panel-render",
        "color-picker",
        "自定义面板",
        "使用 panelRender 添加标题或调整预设色与选择器的布局",
        panel_render,
        javascript=COLOR_PICKER_JS,
    ),
    DemoSpec(
        "color-picker-style-class",
        "color-picker",
        "自定义语义结构的样式和类",
        "通过 classNames 和 styles 对象或函数定制语义结构",
        semantic_style,
        javascript=COLOR_PICKER_JS,
    ),
    DemoSpec(
        "color-picker-dash-state",
        "color-picker",
        "Dash 状态回调",
        "区分连续变化、完成选择、格式、展开和清除事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    app.clientside_callback(
        """
        function (_nChanges, value) {
            return value;
        }
        """,
        Output("color-picker-controlled-change", "value"),
        Input("color-picker-controlled-change", "value"),
        State("color-picker-controlled-change", "value"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("color-picker-controlled-complete", "value"),
        Input("color-picker-controlled-complete", "completeValue"),
        State("color-picker-controlled-complete", "completeValue"),
        prevent_initial_call=True,
    )
    def sync_completed_color(_, complete_value):
        return complete_value

    @app.callback(
        Output("color-picker-trigger-button", "style"),
        Output("color-picker-trigger-value", "children"),
        Input("color-picker-custom-trigger", "value"),
    )
    def update_color_trigger(value):
        return {"background": value}, value

    @app.callback(
        Output("color-picker-state-output", "code"),
        inputs={
            "value": Input("color-picker-state", "value"),
            "complete_value": Input("color-picker-state", "completeValue"),
            "format_": Input("color-picker-state", "format"),
            "open_": Input("color-picker-state", "open"),
            "value_2": Input("color-picker-state", "value"),
            "completeValue": Input("color-picker-state", "completeValue"),
            "value_3": Input("color-picker-state", "value"),
        },
    )
    def show_color_picker_state(
        value,
        complete_value,
        format_,
        open_,
        value_2,
        completeValue,
        value_3,
    ):
        return (
            f"value={value!r}, value={value}\n"
            f"completeValue={complete_value!r}, completeValue={completeValue}\n"
            f"format={format_!r}\n"
            f"open={open_!r}\n"
            f"value={value}"
        )
