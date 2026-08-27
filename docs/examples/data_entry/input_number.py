from __future__ import annotations

from typing import Any

from dash import Input, Output, State, html

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return dac.InputNumber(min=1, max=10, defaultValue=3)


def disabled():
    return dac.Flex(
        [
            dac.InputNumber(
                id="input-number-disabled",
                min=1,
                max=10,
                defaultValue=3,
                disabled=True,
            ),
            dac.Button(
                "切换禁用状态",
                id="input-number-disabled-toggle",
                type="primary",
            ),
        ],
        vertical=True,
        gap="middle",
        align="flex-start",
    )


def formatter():
    return dac.Space(
        [
            dac.InputNumber(
                defaultValue=1000,
                formatter={"function": "inputNumber.currencyFormatter"},
                parser={"function": "inputNumber.currencyParser"},
                style={"width": 160},
            ),
            dac.InputNumber(
                defaultValue=100,
                min=0,
                max=100,
                formatter={"function": "inputNumber.percentFormatter"},
                parser={"function": "inputNumber.percentParser"},
                style={"width": 160},
            ),
        ],
        wrap=True,
    )


def change_on_wheel():
    return dac.Flex(
        [
            dac.InputNumber(
                id="input-number-wheel",
                min=1,
                max=10,
                value=3,
                changeOnWheel=True,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "value=3\nstepInfo=None",
                            id="input-number-wheel-output",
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
        align="flex-start",
    )


def spinner():
    shared: dict[str, Any] = {
        "mode": "spinner",
        "min": 1,
        "max": 10,
        "defaultValue": 3,
        "style": {"width": 150},
    }
    return dac.Flex(
        [
            dac.InputNumber(**shared, placeholder="描边"),
            dac.InputNumber(**shared, variant="filled", placeholder="填充"),
        ],
        vertical=True,
        gap="medium",
    )


def prefix_suffix():
    return dac.Flex(
        [
            dac.InputNumber(prefix="￥", style={"width": "100%"}),
            dac.CompactSpace(
                [
                    dac.AddonSpace(dac.Icon(icon="user-outlined")),
                    dac.InputNumber(prefix="￥", style={"width": "100%"}),
                ],
                block=True,
            ),
            dac.InputNumber(prefix="￥", disabled=True, style={"width": "100%"}),
            dac.InputNumber(suffix="RMB", style={"width": "100%"}),
        ],
        vertical=True,
        gap="medium",
        className="w-full",
    )


def custom_controls():
    return dac.InputNumber(
        controls={
            "upIcon": dac.Icon(icon="arrow-up-outlined"),
            "downIcon": dac.Icon(icon="arrow-down-outlined"),
        }
    )


def focus():
    return dac.Space(
        [
            dac.Space(
                [
                    dac.Button("聚焦到开头", id="input-number-focus-start"),
                    dac.Button("聚焦到末尾", id="input-number-focus-end"),
                    dac.Button("聚焦并全选", id="input-number-focus-all"),
                    dac.Button("聚焦但不滚动", id="input-number-focus-prevent"),
                ],
                wrap=True,
            ),
            dac.InputNumber(
                id="input-number-focus",
                defaultValue=999,
                style={"width": "100%"},
            ),
            html.Span(id="input-number-focus-result", className="text-[var(--ant-color-text-secondary)]"),
        ],
        vertical=True,
        className="w-full",
    )


def sizes():
    return dac.Space(
        [
            dac.InputNumber(size="large", min=1, max=100000, defaultValue=3),
            dac.InputNumber(min=1, max=100000, defaultValue=3),
            dac.InputNumber(size="small", min=1, max=100000, defaultValue=3),
        ],
        wrap=True,
    )


def high_precision():
    return dac.InputNumber(
        defaultValue="1",
        min="0",
        max="10",
        step="0.00000000000001",
        stringMode=True,
        style={"width": 200},
    )


def keyboard():
    return dac.Space(
        [
            dac.InputNumber(
                id="input-number-keyboard",
                min=1,
                max=10,
                keyboard=True,
                defaultValue=3,
            ),
            dac.Checkbox(
                "启用键盘操作",
                id="input-number-keyboard-toggle",
                checked=True,
            ),
        ]
    )


def variants():
    return dac.Flex(
        [
            dac.InputNumber(placeholder="描边", style={"width": 200}),
            dac.InputNumber(placeholder="填充", variant="filled", style={"width": 200}),
            dac.InputNumber(placeholder="无边框", variant="borderless", style={"width": 200}),
            dac.InputNumber(placeholder="下划线", variant="underlined", style={"width": 200}),
        ],
        vertical=True,
        gap=12,
    )


def out_of_range():
    return dac.Space(
        [
            dac.InputNumber(
                id="input-number-out-of-range",
                min=1,
                max=10,
                value=99,
            ),
            dac.Button(
                "重置",
                id="input-number-out-of-range-reset",
                type="primary",
            ),
        ]
    )


def status():
    return dac.Space(
        [
            dac.InputNumber(status="error", style={"width": "100%"}),
            dac.InputNumber(status="warning", style={"width": "100%"}),
            dac.InputNumber(
                status="error",
                prefix=dac.Icon(icon="clock-circle-outlined"),
                style={"width": "100%"},
            ),
            dac.InputNumber(
                status="warning",
                prefix=dac.Icon(icon="clock-circle-outlined"),
                style={"width": "100%"},
            ),
        ],
        vertical=True,
        className="w-full",
    )


def semantic_style():
    shared: dict[str, Any] = {"classNames": {"root": "w-[200px]"}}
    return dac.Flex(
        [
            dac.InputNumber(
                **shared,
                styles={"input": {"fontSize": 14}},
                placeholder="对象",
            ),
            dac.InputNumber(
                **shared,
                styles={"function": "inputNumber.semanticStyles"},
                placeholder="函数",
                size="large",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.InputNumber(
                id="input-number-state",
                value=3,
                persistence=True,
                persisted_props=["value"],
                persistence_type="local",
                min=1,
                max=10,
                stepValue=None,
                stepInfo=None,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "value=3\nn_changes=0\nn_submit=0\nn_blur=0\nn_steps=0\nstepValue=None\nstepInfo=None",
                            id="input-number-state-output",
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
        align="flex-start",
    )


INPUT_NUMBER_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.inputNumber = dacfuncs.inputNumber || {};

dacfuncs.inputNumber.currencyFormatter = function (value) {
    var parts = String(value == null ? "" : value).split(".");
    var integer = parts[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g, ",");
    return "$ " + integer + (parts[1] ? "." + parts[1] : "");
};

dacfuncs.inputNumber.currencyParser = function (value) {
    return String(value || "").replace(/\\$\\s?|,/g, "");
};

dacfuncs.inputNumber.percentFormatter = function (value) {
    return String(value == null ? "" : value) + "%";
};

dacfuncs.inputNumber.percentParser = function (value) {
    return String(value || "").replace("%", "");
};

dacfuncs.inputNumber.semanticStyles = function (info) {
    if (info && info.props && info.props.size === "large") {
        return {
            root: {
                backgroundColor: "color-mix(in srgb, var(--ant-color-bg-container) 50%, transparent)",
                borderColor: "#722ed1"
            }
        };
    }
    return {};
};
"""

DISABLED_CALLBACK = """
@app.callback(
    Output("input-number-disabled", "disabled"),
    Input("input-number-disabled-toggle", "n_clicks"),
    State("input-number-disabled", "disabled"),
    prevent_initial_call=True,
)
def toggle_input_number_disabled(_, disabled):
    return not disabled
"""

WHEEL_CALLBACK = """
@app.callback(
    Output("input-number-wheel-output", "code"),
    Input("input-number-wheel", "value"),
    Input("input-number-wheel", "stepInfo"),
)
def show_wheel_state(value, step_info):
    return f"value={value!r}\\nstepInfo={step_info!r}"
"""

FOCUS_CALLBACK = """
app.clientside_callback(
    '''
    function (start, end, all, preventScroll) {
        var triggered = dash_clientside.callback_context.triggered[0];
        if (!triggered) {
            return dash_clientside.no_update;
        }
        var buttonId = triggered.prop_id.split(".")[0];
        var input = document.querySelector("#input-number-focus input");
        if (!input) {
            return dash_clientside.no_update;
        }
        input.focus({preventScroll: buttonId === "input-number-focus-prevent"});
        var cursor = buttonId.endsWith("-start") ? "start" :
            buttonId.endsWith("-end") ? "end" :
            buttonId.endsWith("-all") ? "all" : null;
        if (cursor && typeof input.setSelectionRange === "function") {
            var length = input.value.length;
            try {
                input.setSelectionRange(
                    cursor === "end" ? length : 0,
                    cursor === "all" ? length : (cursor === "end" ? length : 0)
                );
            } catch (_) {}
        }
        var preferences = JSON.parse(localStorage.getItem("usage-preferences") || "null");
        return preferences && preferences.locale === "en-us" ? "Focused" : "已聚焦";
    }
    ''',
    Output("input-number-focus-result", "children"),
    Input("input-number-focus-start", "n_clicks"),
    Input("input-number-focus-end", "n_clicks"),
    Input("input-number-focus-all", "n_clicks"),
    Input("input-number-focus-prevent", "n_clicks"),
    prevent_initial_call=True,
)
"""

KEYBOARD_CALLBACK = """
@app.callback(
    Output("input-number-keyboard", "keyboard"),
    Input("input-number-keyboard-toggle", "checked"),
)
def toggle_input_number_keyboard(checked):
    return checked
"""

OUT_OF_RANGE_CALLBACK = """
@app.callback(
    Output("input-number-out-of-range", "value"),
    Input("input-number-out-of-range-reset", "n_clicks"),
    prevent_initial_call=True,
)
def reset_out_of_range(_):
    return 99
"""

STATE_CALLBACK = """
@app.callback(
    Output("input-number-state-output", "code"),
    Input("input-number-state", "value"),
    Input("input-number-state", "value"),
    Input("input-number-state", "n_submit"),
    Input("input-number-state", "n_blur"),
    Input("input-number-state", "stepInfo"),
    Input("input-number-state", "stepValue"),
    Input("input-number-state", "stepInfo"),
)
def show_input_number_state(value, value, n_submit, n_blur, stepInfo, step_value, step_info):
    return (
        f"value={value!r}\\n"
        f"value={value}\\n"
        f"n_submit={n_submit}\\n"
        f"n_blur={n_blur}\\n"
        f"stepInfo={stepInfo}\\n"
        f"stepValue={step_value!r}\\n"
        f"stepInfo={step_info!r}"
    )
"""

DEMOS = (
    DemoSpec("input-number-basic", "input-number", "基本", "基础的数字输入框。", basic),
    DemoSpec(
        "input-number-disabled",
        "input-number",
        "不可用",
        "点击按钮切换可用状态。",
        disabled,
        python_callback=DISABLED_CALLBACK,
    ),
    DemoSpec(
        "input-number-formatter",
        "input-number",
        "格式化展示",
        "通过 formatter 格式化展示值，并使用 parser 转换回数值。",
        formatter,
        javascript=INPUT_NUMBER_JS,
    ),
    DemoSpec(
        "input-number-wheel",
        "input-number",
        "鼠标滚轮",
        "启用鼠标滚轮控制，并读取步进事件信息。",
        change_on_wheel,
        python_callback=WHEEL_CALLBACK,
    ),
    DemoSpec("input-number-spinner", "input-number", "拨轮", "使用 spinner 模式展示数字拨轮。", spinner),
    DemoSpec(
        "input-number-prefix-suffix",
        "input-number",
        "前缀/后缀",
        "在输入框中添加前缀、后缀或紧凑组合。",
        prefix_suffix,
        wide=True,
    ),
    DemoSpec(
        "input-number-controls",
        "input-number",
        "自定义增减按钮",
        "通过 controls 设置自定义增减图标。",
        custom_controls,
    ),
    DemoSpec(
        "input-number-focus",
        "input-number",
        "聚焦",
        "使用浏览器端回调实现 React ref 的聚焦和光标选项。",
        focus,
        python_callback=FOCUS_CALLBACK,
        wide=True,
    ),
    DemoSpec("input-number-size", "input-number", "三种大小", "展示大、中、小三种尺寸。", sizes, wide=True),
    DemoSpec(
        "input-number-digit",
        "input-number",
        "高精度小数",
        "通过 stringMode 保留高精度小数的字符串值。",
        high_precision,
    ),
    DemoSpec(
        "input-number-keyboard",
        "input-number",
        "键盘行为",
        "通过 keyboard 控制方向键步进。",
        keyboard,
        python_callback=KEYBOARD_CALLBACK,
    ),
    DemoSpec(
        "input-number-variant",
        "input-number",
        "形态变体",
        "展示 outlined、filled、borderless 和 underlined 四种形态。",
        variants,
    ),
    DemoSpec(
        "input-number-out-of-range",
        "input-number",
        "超出边界",
        "受控值超出 min 和 max 时展示警告样式。",
        out_of_range,
        python_callback=OUT_OF_RANGE_CALLBACK,
    ),
    DemoSpec(
        "input-number-status",
        "input-number",
        "自定义状态",
        "使用 status 展示错误或警告状态。",
        status,
    ),
    DemoSpec(
        "input-number-style-class",
        "input-number",
        "自定义语义结构的样式和类",
        "通过 classNames 和 styles 对象或函数定制语义结构。",
        semantic_style,
        javascript=INPUT_NUMBER_JS,
    ),
    DemoSpec(
        "input-number-dash-state",
        "input-number",
        "Dash 状态回调",
        "区分值变化、回车、失焦和步进操作。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
        wide=True,
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("input-number-disabled", "disabled"),
        Input("input-number-disabled-toggle", "n_clicks"),
        State("input-number-disabled", "disabled"),
        prevent_initial_call=True,
    )
    def toggle_input_number_disabled(_, disabled):
        return not disabled

    @app.callback(
        Output("input-number-wheel-output", "code"),
        Input("input-number-wheel", "value"),
        Input("input-number-wheel", "stepInfo"),
    )
    def show_wheel_state(value, step_info):
        return f"value={value!r}\nstepInfo={step_info!r}"

    app.clientside_callback(
        """
        function (start, end, all, preventScroll) {
            var triggered = dash_clientside.callback_context.triggered[0];
            if (!triggered) {
                return dash_clientside.no_update;
            }
            var buttonId = triggered.prop_id.split(".")[0];
            var input = document.querySelector("#input-number-focus input");
            if (!input) {
                return dash_clientside.no_update;
            }
            input.focus({preventScroll: buttonId === "input-number-focus-prevent"});
            var cursor = buttonId.endsWith("-start") ? "start" :
                buttonId.endsWith("-end") ? "end" :
                buttonId.endsWith("-all") ? "all" : null;
            if (cursor && typeof input.setSelectionRange === "function") {
                var length = input.value.length;
                try {
                    input.setSelectionRange(
                        cursor === "end" ? length : 0,
                        cursor === "all" ? length : (cursor === "end" ? length : 0)
                    );
                } catch (_) {}
            }
            var preferences = JSON.parse(localStorage.getItem("usage-preferences") || "null");
            return preferences && preferences.locale === "en-us" ? "Focused" : "已聚焦";
        }
        """,
        Output("input-number-focus-result", "children"),
        Input("input-number-focus-start", "n_clicks"),
        Input("input-number-focus-end", "n_clicks"),
        Input("input-number-focus-all", "n_clicks"),
        Input("input-number-focus-prevent", "n_clicks"),
        prevent_initial_call=True,
    )

    @app.callback(Output("input-number-keyboard", "keyboard"), Input("input-number-keyboard-toggle", "checked"))
    def toggle_input_number_keyboard(checked):
        return checked

    @app.callback(
        Output("input-number-out-of-range", "value"),
        Input("input-number-out-of-range-reset", "n_clicks"),
        prevent_initial_call=True,
    )
    def reset_out_of_range(_):
        return 99

    @app.callback(
        Output("input-number-state-output", "code"),
        inputs={
            "value": Input("input-number-state", "value"),
            "value_2": Input("input-number-state", "value"),
            "n_submit": Input("input-number-state", "n_submit"),
            "n_blur": Input("input-number-state", "n_blur"),
            "stepInfo": Input("input-number-state", "stepInfo"),
            "step_value": Input("input-number-state", "stepValue"),
            "step_info": Input("input-number-state", "stepInfo"),
        },
    )
    def show_input_number_state(value, value_2, n_submit, n_blur, stepInfo, step_value, step_info):
        return (
            f"value={value!r}\n"
            f"value={value}\n"
            f"n_submit={n_submit}\n"
            f"n_blur={n_blur}\n"
            f"stepInfo={stepInfo}\n"
            f"stepValue={step_value!r}\n"
            f"stepInfo={step_info!r}"
        )
