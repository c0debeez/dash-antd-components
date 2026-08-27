from __future__ import annotations

from dash import Input, Output, State, ctx

import dash_antd_components as dac

from ...i18n import localize_component, normalize_locale
from ..spec import DemoSpec

PLAIN_OPTIONS = ["Apple", "Pear", "Orange"]


def basic():
    return dac.Checkbox("复选框", id="checkbox-basic-control", checked=False)


def controlled():
    return dac.Flex(
        [
            dac.Checkbox(
                "已选中 - 已启用",
                id="checkbox-controlled",
                checked=True,
                disabled=False,
            ),
            dac.Flex(
                [
                    dac.Button("取消选中", id="checkbox-toggle-checked", size="small", type="primary"),
                    dac.Button("禁用", id="checkbox-toggle-disabled", size="small", type="primary"),
                ],
                gap="small",
            ),
        ],
        vertical=True,
        gap="small",
    )


def check_all():
    return dac.Flex(
        [
            dac.Checkbox(
                "全选",
                id="checkbox-check-all",
                checked=False,
                indeterminate=True,
            ),
            dac.Divider(),
            dac.CheckboxGroup(
                id="checkbox-check-all-group",
                options=PLAIN_OPTIONS,
                value=["Apple", "Orange"],
            ),
        ],
        vertical=True,
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Checkbox(
                "对象样式",
                defaultChecked=True,
                styles={
                    "icon": {"borderRadius": 6},
                    "label": {"color": "var(--ant-color-primary)"},
                },
            ),
            dac.Checkbox(
                "函数类名",
                checked=True,
                classNames={"function": "checkbox.semanticClassNames"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def disabled():
    return dac.Flex(
        [
            dac.Checkbox("未选中", disabled=True),
            dac.Checkbox("部分选中", disabled=True, indeterminate=True),
            dac.Checkbox("已选中", disabled=True, defaultChecked=True),
        ],
        vertical=True,
        gap="medium",
    )


def group():
    object_options: list[dac.CheckboxGroup.Options] = [
        {"label": "Apple", "value": "Apple"},
        {"label": "Pear", "value": "Pear"},
        {"label": "Orange", "value": "Orange"},
    ]
    return dac.Flex(
        [
            dac.CheckboxGroup(options=PLAIN_OPTIONS, defaultValue=["Apple"]),
            dac.CheckboxGroup(options=object_options, defaultValue=["Pear"]),
            dac.CheckboxGroup(options=PLAIN_OPTIONS, defaultValue=["Apple"], disabled=True),
        ],
        vertical=True,
        gap="medium",
    )


def layout():
    return dac.CheckboxGroup(
        [
            dac.Row(
                [
                    dac.Col(dac.Checkbox("A", value="A"), span=8),
                    dac.Col(dac.Checkbox("B", value="B"), span=8),
                    dac.Col(dac.Checkbox("C", value="C"), span=8),
                    dac.Col(dac.Checkbox("D", value="D"), span=8),
                    dac.Col(dac.Checkbox("E", value="E"), span=8),
                ]
            )
        ],
        value=[],
        style={"width": "100%"},
    )


def dash_state():
    return dac.Flex(
        [
            dac.Checkbox(
                "监听状态",
                id="checkbox-state",
                checked=False,
                persistence=True,
                persisted_props=["checked"],
                persistence_type="local",
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "checked=False\nn_changes=0\nn_focus=0\nn_blur=0",
                            id="checkbox-state-output",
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
    )


CHECKBOX_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.checkbox = dacfuncs.checkbox || {};

dacfuncs.checkbox.semanticClassNames = function (info) {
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

CONTROLLED_CALLBACK = """
@app.callback(
    Output("checkbox-controlled", "checked"),
    Output("checkbox-controlled", "disabled"),
    Output("checkbox-controlled", "children"),
    Output("checkbox-toggle-checked", "children"),
    Output("checkbox-toggle-disabled", "children"),
    Input("checkbox-controlled", "value"),
    Input("checkbox-toggle-checked", "n_clicks"),
    Input("checkbox-toggle-disabled", "n_clicks"),
    State("checkbox-controlled", "checked"),
    State("checkbox-controlled", "disabled"),
    State("usage-preferences", "data"),
    prevent_initial_call=True,
)
def update_controlled_checkbox(_, __, ___, checked, disabled, preferences):
    if ctx.triggered_id == "checkbox-toggle-checked":
        checked = not checked
    elif ctx.triggered_id == "checkbox-toggle-disabled":
        disabled = not disabled
    locale = normalize_locale(preferences)
    checked_label = localize_component("已选中" if checked else "未选中", locale)
    disabled_label = localize_component("已禁用" if disabled else "已启用", locale)
    return (
        checked,
        disabled,
        f"{checked_label} - {disabled_label}",
        localize_component("取消选中" if checked else "选中", locale),
        localize_component("启用" if disabled else "禁用", locale),
    )
"""

CHECK_ALL_CALLBACK = """
@app.callback(
    Output("checkbox-check-all", "checked"),
    Output("checkbox-check-all", "indeterminate"),
    Output("checkbox-check-all-group", "value"),
    Input("checkbox-check-all", "value"),
    Input("checkbox-check-all-group", "value"),
    State("checkbox-check-all", "checked"),
    State("checkbox-check-all-group", "value"),
    prevent_initial_call=True,
)
def synchronize_checkboxes(_, __, check_all, values):
    values = PLAIN_OPTIONS if ctx.triggered_id == "checkbox-check-all" and check_all else (
        [] if ctx.triggered_id == "checkbox-check-all" else (values or [])
    )
    return len(values) == len(PLAIN_OPTIONS), 0 < len(values) < len(PLAIN_OPTIONS), values
"""

STATE_CALLBACK = """
@app.callback(
    Output("checkbox-state-output", "code"),
    Input("checkbox-state", "checked"),
    Input("checkbox-state", "value"),
    Input("checkbox-state", "n_blur"),
    Input("checkbox-state", "n_blur"),
)
def show_checkbox_state(checked, value, n_blur, n_blur):
    return (
        f"checked={checked!r}\\n"
        f"value={value}\\n"
        f"n_blur={n_blur}\\n"
        f"n_blur={n_blur}"
    )
"""

DEMOS = (
    DemoSpec("checkbox-basic", "checkbox", "基本", "基础的 Checkbox 用法", basic),
    DemoSpec(
        "checkbox-controlled",
        "checkbox",
        "受控的 Checkbox",
        "通过 checked 和 disabled 控制复选框状态",
        controlled,
        python_callback=CONTROLLED_CALLBACK,
    ),
    DemoSpec(
        "checkbox-check-all",
        "checkbox",
        "全选",
        "在 CheckboxGroup 中实现全选和半选状态",
        check_all,
        python_callback=CHECK_ALL_CALLBACK,
    ),
    DemoSpec(
        "checkbox-style-class",
        "checkbox",
        "自定义语义结构的样式和类",
        "通过 styles 对象和 classNames 函数定制语义结构",
        semantic_style,
        javascript=CHECKBOX_JS,
    ),
    DemoSpec("checkbox-disabled", "checkbox", "不可用", "展示禁用、半选和已选中状态", disabled),
    DemoSpec("checkbox-group", "checkbox", "Checkbox 组", "使用字符串或对象配置一组复选框", group),
    DemoSpec("checkbox-layout", "checkbox", "布局", "通过 Grid 布局 CheckboxGroup 的子项", layout, wide=True),
    DemoSpec(
        "checkbox-dash-state",
        "checkbox",
        "Dash 状态回调",
        "区分选中变化、聚焦和失焦事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("checkbox-controlled", "checked"),
        Output("checkbox-controlled", "disabled"),
        Output("checkbox-controlled", "children"),
        Output("checkbox-toggle-checked", "children"),
        Output("checkbox-toggle-disabled", "children"),
        prevent_initial_call=True,
        inputs={
            "_": Input("checkbox-controlled", "checked"),
            "__": Input("checkbox-toggle-checked", "n_clicks"),
            "___": Input("checkbox-toggle-disabled", "n_clicks"),
            "checked": State("checkbox-controlled", "checked"),
            "disabled": State("checkbox-controlled", "disabled"),
            "preferences": State("usage-preferences", "data"),
        },
    )
    def update_controlled_checkbox(_, __, ___, checked, disabled, preferences):
        if ctx.triggered_id == "checkbox-toggle-checked":
            checked = not checked
        elif ctx.triggered_id == "checkbox-toggle-disabled":
            disabled = not disabled
        locale = normalize_locale(preferences)
        checked_label = localize_component("已选中" if checked else "未选中", locale)
        disabled_label = localize_component("已禁用" if disabled else "已启用", locale)
        return (
            checked,
            disabled,
            f"{checked_label} - {disabled_label}",
            localize_component("取消选中" if checked else "选中", locale),
            localize_component("启用" if disabled else "禁用", locale),
        )

    @app.callback(
        Output("checkbox-check-all", "checked"),
        Output("checkbox-check-all", "indeterminate"),
        Output("checkbox-check-all-group", "value"),
        prevent_initial_call=True,
        inputs={
            "_": Input("checkbox-check-all", "checked"),
            "__": Input("checkbox-check-all-group", "value"),
            "check_all": State("checkbox-check-all", "checked"),
            "values": State("checkbox-check-all-group", "value"),
        },
    )
    def synchronize_checkboxes(_, __, check_all, values):
        if ctx.triggered_id == "checkbox-check-all":
            values = PLAIN_OPTIONS if check_all else []
        else:
            values = values or []
        return len(values) == len(PLAIN_OPTIONS), 0 < len(values) < len(PLAIN_OPTIONS), values

    @app.callback(
        Output("checkbox-state-output", "code"),
        inputs={
            "checked": Input("checkbox-state", "checked"),
            "value": Input("checkbox-state", "checked"),
            "n_blur": Input("checkbox-state", "n_blur"),
            "blur_2": Input("checkbox-state", "n_blur"),
        },
    )
    def show_checkbox_state(checked, value, n_blur, blur_2):
        return f"checked={checked!r}\nn_changes={value}\nn_focus={n_blur}\nn_blur={n_blur}"
