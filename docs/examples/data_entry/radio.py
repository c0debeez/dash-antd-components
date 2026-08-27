from __future__ import annotations

from dash import Input, Output, State, ctx, html

import dash_antd_components as dac

from ..spec import DemoSpec

FRUIT_OPTIONS = [
    {"label": "Apple", "value": "Apple"},
    {"label": "Pear", "value": "Pear"},
    {"label": "Orange", "value": "Orange"},
]


def _city_buttons(disabled=()):
    return [
        dac.RadioButton("Hangzhou", value="a", disabled="a" in disabled),
        dac.RadioButton("Shanghai", value="b", disabled="b" in disabled),
        dac.RadioButton("Beijing", value="c", disabled="c" in disabled),
        dac.RadioButton("Chengdu", value="d", disabled="d" in disabled),
    ]


def basic():
    return dac.Radio("Radio", id="radio-basic-control", checked=False)


def disabled():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Radio("Disabled", id="radio-disabled-off", checked=False, disabled=True),
                    dac.Radio("Disabled", id="radio-disabled-on", checked=True, disabled=True),
                ],
                gap="small",
            ),
            dac.Button("切换禁用状态", id="radio-toggle-disabled", type="primary"),
        ],
        vertical=True,
        gap="middle",
    )


def group():
    return dac.RadioGroup(
        id="radio-group-control",
        value=1,
        options=[
            {
                "value": 1,
                "className": "option-1",
                "label": dac.Flex(
                    [dac.Icon(icon="line-chart-outlined", style={"fontSize": 18}), "LineChart"],
                    gap="small",
                    justify="center",
                    align="center",
                    vertical=True,
                ),
            },
            {
                "value": 2,
                "className": "option-2",
                "label": dac.Flex(
                    [dac.Icon(icon="dot-chart-outlined", style={"fontSize": 18}), "DotChart"],
                    gap="small",
                    justify="center",
                    align="center",
                    vertical=True,
                ),
            },
            {
                "value": 3,
                "className": "option-3",
                "label": dac.Flex(
                    [dac.Icon(icon="bar-chart-outlined", style={"fontSize": 18}), "BarChart"],
                    gap="small",
                    justify="center",
                    align="center",
                    vertical=True,
                ),
            },
            {
                "value": 4,
                "className": "option-4",
                "label": dac.Flex(
                    [dac.Icon(icon="pie-chart-outlined", style={"fontSize": 18}), "PieChart"],
                    gap="small",
                    justify="center",
                    align="center",
                    vertical=True,
                ),
            },
        ],
    )


def _vertical_options(value=1):
    return [
        {"value": 1, "style": {"height": 32, "lineHeight": "32px"}, "label": "Option A"},
        {"value": 2, "style": {"height": 32, "lineHeight": "32px"}, "label": "Option B"},
        {"value": 3, "style": {"height": 32, "lineHeight": "32px"}, "label": "Option C"},
        {
            "value": 4,
            "style": {"height": 32, "lineHeight": "32px"},
            "label": dac.Flex(
                [
                    "More...",
                    *(
                        [
                            dac.Input(
                                variant="filled",
                                placeholder="请输入",
                                style={"width": 120, "marginInlineStart": 12},
                            )
                        ]
                        if value == 4
                        else []
                    ),
                ],
                align="center",
            ),
        },
    ]


def vertical():
    return dac.Flex(
        [
            html.Div(
                dac.RadioGroup(
                    id="radio-vertical-control",
                    value=1,
                    options=_vertical_options(),
                    style={"display": "flex", "flexDirection": "column"},
                ),
                style={"flex": 1},
            ),
            html.Div(
                dac.RadioGroup(
                    options=[
                        {"label": "Apple", "value": "Apple", "className": "label-1"},
                        {"label": "Pear", "value": "Pear", "className": "label-2"},
                        {"label": "Orange", "value": "Orange", "title": "Orange", "className": "label-3"},
                    ],
                    optionType="button",
                    style={"display": "flex", "flexDirection": "column"},
                ),
                style={"flex": 1},
            ),
        ],
        align="start",
        gap="large",
    )


def block():
    return dac.Flex(
        [
            dac.RadioGroup(block=True, options=FRUIT_OPTIONS, value="Apple"),
            dac.RadioGroup(
                block=True,
                options=FRUIT_OPTIONS,
                value="Apple",
                persistence=True,
                persisted_props=["value"],
                persistence_type="local",
                optionType="button",
                buttonStyle="solid",
            ),
            dac.RadioGroup(block=True, options=FRUIT_OPTIONS, value="Pear", optionType="button"),
        ],
        vertical=True,
        gap="middle",
        className="w-full",
    )


def options():
    options_with_disabled = [
        {"label": "Apple", "value": "Apple", "className": "label-1"},
        {"label": "Pear", "value": "Pear", "className": "label-2"},
        {"label": "Orange", "value": "Orange", "className": "label-3", "disabled": True},
    ]
    return dac.Flex(
        [
            dac.RadioGroup(options=["Apple", "Pear", "Orange"], value="Apple"),
            dac.RadioGroup(options=options_with_disabled, value="Apple"),
            dac.RadioGroup(options=FRUIT_OPTIONS, value="Apple", optionType="button"),
            dac.RadioGroup(
                options=options_with_disabled,
                value="Apple",
                optionType="button",
                buttonStyle="solid",
            ),
        ],
        vertical=True,
        gap="middle",
    )


def button():
    return dac.Flex(
        [
            dac.RadioGroup(_city_buttons(), value="a"),
            dac.RadioGroup(_city_buttons(disabled=("b",)), value="a"),
            dac.RadioGroup(_city_buttons(), value="a", disabled=True),
        ],
        vertical=True,
        gap="middle",
    )


def with_name():
    return dac.RadioGroup(
        name="radiogroup",
        value=1,
        options=[
            {"value": 1, "label": "A"},
            {"value": 2, "label": "B"},
            {"value": 3, "label": "C"},
            {"value": 4, "label": "D"},
        ],
    )


def size():
    return dac.Flex(
        [
            dac.RadioGroup(_city_buttons(), value="a", size="large"),
            dac.RadioGroup(_city_buttons(), value="a"),
            dac.RadioGroup(_city_buttons(), value="a", size="small"),
        ],
        vertical=True,
        gap="middle",
    )


def solid():
    return dac.Flex(
        [
            dac.RadioGroup(_city_buttons(), value="a", buttonStyle="solid"),
            dac.RadioGroup(_city_buttons(disabled=("b",)), value="c", buttonStyle="solid"),
        ],
        vertical=True,
        gap="middle",
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Radio(
                "对象样式",
                id="radio-object-style",
                name="radio-style-class",
                checked=True,
                styles={"icon": {"borderRadius": 6}, "label": {"color": "var(--ant-color-primary)"}},
            ),
            dac.Radio(
                "函数类名",
                id="radio-function-class",
                name="radio-style-class",
                checked=False,
                classNames={"function": "radio.semanticClassNames"},
            ),
        ],
        vertical=True,
        gap="middle",
    )


def dash_state():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="radio-state",
                options=[
                    {"label": "Apple", "value": "Apple"},
                    {"label": "Pear", "value": "Pear"},
                    {"label": "Orange", "value": "Orange"},
                ],
                value="Apple",
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "value='Apple'\nn_changes=0",
                            id="radio-state-output",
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
    )


RADIO_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.radio = dacfuncs.radio || {};

dacfuncs.radio.semanticClassNames = function (info) {
    var checked = Boolean(info && info.props && info.props.checked);
    return {
        root: "rounded-md",
        icon: checked
            ? "border-[var(--ant-color-warning)] bg-[var(--ant-color-warning)]"
            : "border-[var(--ant-color-warning)]",
        label: checked
            ? "font-bold text-[var(--ant-color-warning)]"
            : "font-bold text-[var(--ant-color-text-disabled)]"
    };
};
"""

DISABLED_CALLBACK = """
@app.callback(
    Output("radio-disabled-off", "disabled"),
    Output("radio-disabled-on", "disabled"),
    Input("radio-toggle-disabled", "n_clicks"),
    State("radio-disabled-off", "disabled"),
    prevent_initial_call=True,
)
def toggle_radio_disabled(_, disabled):
    return not disabled, not disabled
"""

VERTICAL_CALLBACK = """
@app.callback(
    Output("radio-vertical-control", "options"),
    Input("radio-vertical-control", "value"),
)
def show_radio_more_input(value):
    return _vertical_options(value)
"""

SEMANTIC_CALLBACK = """
@app.callback(
    Output("radio-object-style", "checked"),
    Output("radio-function-class", "checked"),
    Input("radio-object-style", "value"),
    Input("radio-function-class", "value"),
    prevent_initial_call=True,
)
def synchronize_semantic_radios(_, __):
    selected = ctx.triggered_id
    return selected == "radio-object-style", selected == "radio-function-class"
"""

STATE_CALLBACK = """
@app.callback(
    Output("radio-state-output", "code"),
    Input("radio-state", "value"),
    Input("radio-state", "value"),
)
def show_radio_state(value, value):
    return f"value={value!r}\\nn_changes={value}"
"""

DEMOS = (
    DemoSpec("radio-basic", "radio", "基本", "最简单的 Radio 用法。", basic),
    DemoSpec(
        "radio-disabled",
        "radio",
        "不可用",
        "切换单选框的禁用状态。",
        disabled,
        python_callback=DISABLED_CALLBACK,
    ),
    DemoSpec("radio-group", "radio", "单选组合", "一组互斥的 Radio 配合使用。", group),
    DemoSpec(
        "radio-vertical",
        "radio",
        "RadioGroup 垂直",
        "垂直排列 RadioGroup，并在更多选项后显示输入框。",
        vertical,
        python_callback=VERTICAL_CALLBACK,
        wide=True,
    ),
    DemoSpec("radio-block", "radio", "Block 单选组合", "让 RadioGroup 撑满父容器。", block, wide=True),
    DemoSpec(
        "radio-options",
        "radio",
        "RadioGroup 组合 - 配置方式",
        "通过 options 和 optionType 配置单选框。",
        options,
    ),
    DemoSpec("radio-button", "radio", "按钮样式", "按钮样式的单选组合。", button, wide=True),
    DemoSpec(
        "radio-name",
        "radio",
        "单选组合 - 配合 name 使用",
        "为组内原生单选输入设置相同的 name。",
        with_name,
    ),
    DemoSpec("radio-size", "radio", "大小", "大、中、小三种按钮尺寸。", size, wide=True),
    DemoSpec("radio-solid", "radio", "填底的按钮样式", "实色填底的单选按钮样式。", solid, wide=True),
    DemoSpec(
        "radio-style-class",
        "radio",
        "自定义语义结构的样式和类",
        "通过 styles 对象和 classNames 函数定制语义结构。",
        semantic_style,
        javascript=RADIO_JS,
        python_callback=SEMANTIC_CALLBACK,
    ),
    DemoSpec(
        "radio-dash-state",
        "radio",
        "Dash 状态回调",
        "通过 value 和 value 区分当前值与变更次数。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("radio-disabled-off", "disabled"),
        Output("radio-disabled-on", "disabled"),
        Input("radio-toggle-disabled", "n_clicks"),
        State("radio-disabled-off", "disabled"),
        prevent_initial_call=True,
    )
    def toggle_radio_disabled(_, disabled):
        return not disabled, not disabled

    @app.callback(Output("radio-vertical-control", "options"), Input("radio-vertical-control", "value"))
    def show_radio_more_input(value):
        return _vertical_options(value)

    @app.callback(
        Output("radio-object-style", "checked"),
        Output("radio-function-class", "checked"),
        Input("radio-object-style", "checked"),
        Input("radio-function-class", "checked"),
        prevent_initial_call=True,
    )
    def synchronize_semantic_radios(_, __):
        selected = ctx.triggered_id
        return selected == "radio-object-style", selected == "radio-function-class"

    @app.callback(
        Output("radio-state-output", "code"),
        Input("radio-state", "value"),
        Input("radio-state", "value"),
    )
    def show_radio_state(value, value_2):
        return f"value={value!r}\nn_changes={value}"
