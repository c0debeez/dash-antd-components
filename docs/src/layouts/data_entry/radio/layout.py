from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec

FRUIT_OPTIONS = [
    {"label": "Apple", "value": "Apple"},
    {"label": "Pear", "value": "Pear"},
    {"label": "Orange", "value": "Orange"},
]


def city_buttons(disabled=()):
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


def vertical_options(value=1):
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
                    options=vertical_options(),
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
            dac.RadioGroup(city_buttons(), value="a"),
            dac.RadioGroup(city_buttons(disabled=("b",)), value="a"),
            dac.RadioGroup(city_buttons(), value="a", disabled=True),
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
            dac.RadioGroup(city_buttons(), value="a", size="large"),
            dac.RadioGroup(city_buttons(), value="a"),
            dac.RadioGroup(city_buttons(), value="a", size="small"),
        ],
        vertical=True,
        gap="middle",
    )


def solid():
    return dac.Flex(
        [
            dac.RadioGroup(city_buttons(), value="a", buttonStyle="solid"),
            dac.RadioGroup(city_buttons(disabled=("b",)), value="c", buttonStyle="solid"),
        ],
        vertical=True,
        gap="middle",
    )


def radio_class_names(checked):
    return {
        "root": "rounded-md",
        "icon": (
            "border-[var(--ant-color-warning)] bg-[var(--ant-color-warning)]" if checked else "border-[var(--ant-color-warning)]"
        ),
        "label": ("font-bold text-[var(--ant-color-warning)]" if checked else "font-bold text-[var(--ant-color-text-disabled)]"),
    }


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
                "Python 回调类名",
                id="radio-python-class",
                name="radio-style-class",
                checked=False,
                classNames=radio_class_names(False),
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
                        "children": dac.Highlight(
                            "value='Apple'",
                            id="radio-state-output",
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
        gap="middle",
    )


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
    Output("radio-python-class", "checked"),
    Output("radio-python-class", "classNames"),
    Input("radio-object-style", "checked"),
    Input("radio-python-class", "checked"),
    prevent_initial_call=True,
)
def synchronize_semantic_radios(_, __):
    selected = ctx.triggered_id
    checked = selected == "radio-python-class"
    return selected == "radio-object-style", checked, radio_class_names(checked)
"""

STATE_CALLBACK = """
@app.callback(
    Output("radio-state-output", "code"),
    Input("radio-state", "value"),
)
def show_radio_state(value):
    return f"value={value!r}"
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
        "使用 Python 字典配置样式，通过 Dash 回调根据选中状态更新类名。",
        semantic_style,
        python_callback=SEMANTIC_CALLBACK,
    ),
    DemoSpec(
        "radio-dash-state",
        "radio",
        "Dash 状态回调",
        "通过 value 在 Dash 回调中读取当前值。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
