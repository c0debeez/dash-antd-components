from __future__ import annotations

from dash import Input, Output, State

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return dac.Switch(id="switch-basic-control", defaultChecked=True)


def text_and_icon():
    return dac.Flex(
        [
            dac.Switch(checkedChildren="开启", unCheckedChildren="关闭", defaultChecked=True),
            dac.Switch(checkedChildren=1, unCheckedChildren=0, defaultChecked=True),
            dac.Switch(
                checkedChildren=dac.Icon(icon="check-outlined"),
                unCheckedChildren=dac.Icon(icon="close-outlined"),
                defaultChecked=True,
            ),
            dac.Switch(
                checkedChildren=dac.Flex(
                    [dac.Icon(icon="smile-outlined"), "开心"],
                    gap=4,
                    justify="flex-start",
                    align="center",
                ),
                unCheckedChildren=dac.Flex(
                    [dac.Icon(icon="frown-outlined"), "难过"],
                    gap=4,
                    justify="flex-start",
                    align="center",
                ),
                defaultChecked=True,
            ),
        ],
        vertical=True,
        gap="medium",
        align="flex-start",
        justify="flex-start",
    )


def loading():
    return dac.Flex(
        [
            dac.Switch(loading=True, defaultChecked=True),
            dac.Switch(size="small", loading=True),
        ],
        vertical=True,
        gap="medium",
        align="flex-start",
    )


def disabled():
    return dac.Space(
        [
            dac.Switch(id="switch-disabled-control", disabled=True, defaultChecked=True),
            dac.Button("切换禁用状态", id="switch-disabled-toggle", type="primary"),
        ],
        vertical=True,
    )


def size():
    return dac.Flex(
        [
            dac.Switch(defaultChecked=True),
            dac.Switch(size="small", defaultChecked=True),
        ],
        vertical=True,
        gap="medium",
        align="flex-start",
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Switch(
                size="small",
                checkedChildren="on",
                unCheckedChildren="off",
                defaultChecked=True,
                styles={
                    "root": {
                        "backgroundColor": "var(--ant-color-error-bg)",
                    }
                },
                classNames={"root": "w-10"},
            ),
            dac.Switch(
                checkedChildren="on",
                unCheckedChildren="off",
                defaultChecked=True,
                styles={"function": "switch.semanticStyles"},
                classNames={"root": "min-w-12"},
            ),
            dac.Switch(
                defaultChecked=True,
                classNames={
                    "root": "min-w-8",
                    "indicator": "shadow-[var(--ant-box-shadow-secondary)]",
                },
            ),
        ],
        vertical=True,
        gap="medium",
        align="flex-start",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Switch(
                id="switch-state",
                checked=True,
                persistence=True,
                persisted_props=["checked"],
                persistence_type="local",
                checkedChildren="开启",
                unCheckedChildren="关闭",
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "checked=True\nn_changes=0",
                            id="switch-state-output",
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


SWITCH_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.switch = dacfuncs.switch || {};

dacfuncs.switch.semanticStyles = function (info) {
    var isSmall = Boolean(info && info.props && info.props.size === "small");
    return {
        root: {
            backgroundColor: isSmall
                ? "var(--ant-color-warning)"
                : "var(--ant-color-success)"
        },
        content: {
            fontWeight: 600
        },
        indicator: {
            boxShadow: "var(--ant-box-shadow-secondary)"
        }
    };
};
"""

DISABLED_CALLBACK = """
@app.callback(
    Output("switch-disabled-control", "disabled"),
    Input("switch-disabled-toggle", "n_clicks"),
    State("switch-disabled-control", "disabled"),
    prevent_initial_call=True,
)
def toggle_switch_disabled(_, disabled):
    return not disabled
"""

STATE_CALLBACK = """
@app.callback(
    Output("switch-state-output", "code"),
    Input("switch-state", "checked"),
    Input("switch-state", "value"),
)
def show_switch_state(checked, value):
    return f"checked={checked!r}\\nn_changes={value}"
"""

DEMOS = (
    DemoSpec("switch-basic", "switch", "基本", "最简单的 Switch 用法", basic),
    DemoSpec(
        "switch-text-icon",
        "switch",
        "文字和图标",
        "使用文字、数字、图标或组合内容表示两种状态",
        text_and_icon,
    ),
    DemoSpec("switch-loading", "switch", "加载中", "标识开关操作仍在执行中", loading),
    DemoSpec(
        "switch-disabled",
        "switch",
        "不可用",
        "切换 Switch 的禁用状态",
        disabled,
        python_callback=DISABLED_CALLBACK,
    ),
    DemoSpec("switch-size", "switch", "两种大小", '使用 size="small" 显示小号开关', size),
    DemoSpec(
        "switch-style-class",
        "switch",
        "自定义语义结构的样式和类",
        "通过 styles 对象或函数与 classNames 定制 Switch 的语义结构",
        semantic_style,
        javascript=SWITCH_JS,
    ),
    DemoSpec(
        "switch-dash-state",
        "switch",
        "Dash 状态回调",
        "通过 checked 获取当前状态，使用 value 区分状态变化次数",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("switch-disabled-control", "disabled"),
        Input("switch-disabled-toggle", "n_clicks"),
        State("switch-disabled-control", "disabled"),
        prevent_initial_call=True,
    )
    def toggle_switch_disabled(_, disabled):
        return not disabled

    @app.callback(
        Output("switch-state-output", "code"),
        Input("switch-state", "checked"),
        Input("switch-state", "checked"),
    )
    def show_switch_state(checked, value):
        return f"checked={checked!r}\nn_changes={value}"
