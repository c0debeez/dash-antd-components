from __future__ import annotations

import json
from typing import Any

from dash import Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ...i18n import localize_component, normalize_locale
from ..spec import DemoSpec


def basic():
    return dac.Input(placeholder="基本使用")


def sizes():
    icon = dac.Icon(icon="user-outlined")
    return dac.Flex(
        [
            dac.Input(size="large", placeholder="大尺寸", prefix=icon),
            dac.Input(placeholder="默认尺寸", prefix=icon),
            dac.Input(size="small", placeholder="小尺寸", prefix=icon),
        ],
        vertical=True,
        gap="medium",
    )


def variants():
    return dac.Flex(
        [
            dac.Input(placeholder="描边", variant="outlined"),
            dac.Input(placeholder="填充", variant="filled"),
            dac.Input(placeholder="无边框", variant="borderless"),
            dac.Input(placeholder="下划线", variant="underlined"),
            dac.SearchInput(placeholder="填充搜索框", variant="filled"),
        ],
        vertical=True,
        gap="small",
    )


def compact():
    options = [
        {"value": "zhejiang", "label": "浙江"},
        {"value": "jiangsu", "label": "江苏"},
    ]
    return dac.Space(
        [
            dac.CompactSpace(dac.Input(defaultValue="26888888")),
            dac.CompactSpace(
                [
                    dac.Input(defaultValue="0571", style={"width": "20%"}),
                    dac.Input(defaultValue="26888888", style={"width": "80%"}),
                ]
            ),
            dac.CompactSpace(
                [
                    dac.AddonSpace("https://"),
                    dac.SearchInput(placeholder="请输入搜索内容", allowClear=True),
                ]
            ),
            dac.CompactSpace(
                [
                    dac.Input(defaultValue="组合输入框和按钮"),
                    dac.Button("提交", type="primary"),
                ],
                style={"width": "100%"},
            ),
            dac.CompactSpace(
                [
                    dac.Select(defaultValue="zhejiang", options=options),
                    dac.Input(defaultValue="杭州市西湖区"),
                ]
            ),
            dac.CompactSpace(
                [
                    dac.AddonSpace(dac.Icon(icon="search-outlined")),
                    dac.Input(placeholder="大尺寸"),
                    dac.Input(placeholder="另一个输入框"),
                ],
                size="large",
            ),
        ],
        vertical=True,
        size="medium",
        className="w-full",
    )


def search():
    return dac.Space(
        [
            dac.SearchInput(
                id="input-search-basic",
                placeholder="请输入搜索内容",
                value="",
                style={"width": 240},
            ),
            dac.SearchInput(
                id="input-search-clear",
                placeholder="可清除的搜索框",
                allowClear=True,
                value="",
                style={"width": 240},
            ),
            dac.CompactSpace(
                [
                    dac.AddonSpace("https://"),
                    dac.SearchInput(
                        id="input-search-addon",
                        placeholder="请输入搜索内容",
                        allowClear=True,
                        value="",
                    ),
                ]
            ),
            dac.SearchInput(
                id="input-search-button",
                placeholder="请输入搜索内容",
                enterButton=True,
                value="",
            ),
            dac.SearchInput(
                id="input-search-large",
                placeholder="请输入搜索内容",
                allowClear=True,
                enterButton="搜索",
                size="large",
                value="",
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "searchValue=None\nsearchSource=None\nn_searches=0",
                            id="input-search-output",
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
        size="medium",
        className="w-full",
    )


def search_loading():
    return dac.Space(
        [
            dac.SearchInput(placeholder="默认加载状态", loading=True),
            dac.SearchInput(placeholder="带搜索按钮的加载状态", loading=True, enterButton=True),
            dac.SearchInput(
                placeholder="大尺寸加载状态",
                enterButton="搜索",
                size="large",
                loading=True,
            ),
        ],
        vertical=True,
        size="large",
        className="w-full",
    )


def text_area():
    return dac.Space(
        [
            dac.TextAreaInput(rows=4, placeholder="请输入内容"),
            dac.TextAreaInput(rows=4, placeholder="最多输入 6 个字符", maxLength=6),
        ],
        vertical=True,
        size="large",
        className="w-full",
    )


def auto_size_text_area():
    return dac.Space(
        [
            dac.TextAreaInput(placeholder="根据内容行数自动调整高度", autoSize=True),
            dac.TextAreaInput(
                placeholder="限制自动调整的最小和最大行数",
                autoSize={"minRows": 2, "maxRows": 6},
            ),
            dac.TextAreaInput(
                id="input-textarea-controlled",
                value="",
                placeholder="受控的自适应文本域",
                autoSize={"minRows": 3, "maxRows": 5},
            ),
        ],
        vertical=True,
        size="large",
        className="w-full",
    )


def otp():
    shared: dict[str, Any] = {"value": ""}
    return dac.Flex(
        [
            dac.Title("格式化为大写", level=5),
            dac.OTPInput(formatter={"function": "input.otpUppercase"}, **shared),
            dac.Title("禁用", level=5),
            dac.OTPInput(disabled=True, **shared),
            dac.Title("8 位验证码", level=5),
            dac.OTPInput(length=8, **shared),
            dac.Title("填充变体", level=5),
            dac.OTPInput(variant="filled", **shared),
            dac.Title("自定义掩码字符", level=5),
            dac.OTPInput(mask="🔒", **shared),
            dac.Title("组件分隔符", level=5),
            dac.OTPInput(separator=html.Span("/"), **shared),
            dac.Title("函数分隔符", level=5),
            dac.OTPInput(separator={"function": "input.otpSeparator"}, **shared),
        ],
        vertical=True,
        gap="small",
        align="flex-start",
    )


def numeric_tooltip():
    return dac.Tooltip(
        dac.Input(
            id="input-numeric-tooltip",
            value="",
            placeholder="请输入数字",
            type="number",
            style={"width": 160},
        ),
        id="input-numeric-tooltip-popup",
        title="请输入数字",
        trigger=["focus"],
        placement="topLeft",
    )


def prefix_suffix():
    return dac.Space(
        [
            dac.Input(
                placeholder="请输入用户名",
                prefix=dac.Icon(icon="user-outlined", className="text-[var(--ant-color-text-disabled)]"),
                suffix=dac.Tooltip(
                    dac.Icon(icon="info-circle-outlined", className="text-[var(--ant-color-text-secondary)]"),
                    title="补充信息",
                ),
            ),
            dac.Input(prefix="￥", suffix="RMB"),
            dac.Input(prefix="￥", suffix="RMB", disabled=True),
            dac.PasswordInput(
                placeholder="支持后缀图标的密码框",
                suffix=dac.Icon(icon="lock-outlined"),
                value="",
            ),
        ],
        vertical=True,
        size="large",
        className="w-full",
    )


def password():
    return dac.Space(
        [
            dac.PasswordInput(placeholder="请输入密码", value=""),
            dac.PasswordInput(
                id="input-password-controlled",
                placeholder="受控密码显隐",
                value="",
                visible=False,
                visibilityToggle={"visible": False, "tabIndex": 0},
            ),
            dac.Button("显示", id="input-password-toggle", style={"width": 80}),
            dac.PasswordInput(disabled=True, placeholder="禁用的密码框", value=""),
        ],
        vertical=True,
        size="medium",
        className="w-full",
    )


def allow_clear():
    return dac.Space(
        [
            dac.Input(
                placeholder="带清除图标的输入框",
                allowClear=True,
                value="",
            ),
            dac.TextAreaInput(
                placeholder="带清除图标的文本域",
                allowClear=True,
                value="",
            ),
        ],
        vertical=True,
        size="large",
        className="w-full",
    )


def show_count():
    return dac.Flex(
        [
            dac.Input(showCount=True, maxLength=20, value=""),
            dac.TextAreaInput(
                showCount=True,
                maxLength=100,
                value="",
                placeholder="可以调整尺寸",
            ),
            dac.TextAreaInput(
                showCount=True,
                maxLength=100,
                value="",
                placeholder="禁止调整尺寸",
                style={"height": 120, "resize": "none"},
            ),
        ],
        vertical=True,
        gap=32,
    )


def advanced_count():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Title("允许超出最大字符数", level=5),
                    dac.Input(count={"show": True, "max": 10}, defaultValue="Hello, antd!"),
                ],
                vertical=True,
            ),
            dac.Flex(
                [
                    dac.Title("Emoji 按一个字符计数", level=5),
                    dac.Input(
                        count={
                            "show": True,
                            "strategy": {"function": "input.countStrategy"},
                        },
                        defaultValue="🔥🔥🔥",
                    ),
                ],
                vertical=True,
            ),
            dac.Flex(
                [
                    dac.Title("超出后按自定义逻辑截断", level=5),
                    dac.Input(
                        count={
                            "show": True,
                            "max": 6,
                            "strategy": {"function": "input.countStrategy"},
                            "exceedFormatter": {"function": "input.countClip"},
                        },
                        defaultValue="🔥 antd",
                    ),
                ],
                vertical=True,
            ),
        ],
        vertical=True,
        gap="medium",
    )


def statuses():
    clock = dac.Icon(icon="clock-circle-outlined")
    return dac.Space(
        [
            dac.Input(status="error", placeholder="错误"),
            dac.Input(status="warning", placeholder="警告"),
            dac.Input(status="error", prefix=clock, placeholder="带前缀的错误状态"),
            dac.Input(status="warning", prefix=clock, placeholder="带前缀的警告状态"),
        ],
        vertical=True,
        className="w-full",
    )


def focus():
    data_props: dict[str, Any] = {"data-focus-action": "idle"}
    return dac.Space(
        [
            dac.Space(
                [
                    dac.Button("聚焦到开头", id="input-focus-start"),
                    dac.Button("聚焦到末尾", id="input-focus-end"),
                    dac.Button("聚焦并全选", id="input-focus-all"),
                    dac.Button("聚焦且不滚动", id="input-focus-prevent-scroll"),
                ],
                wrap=True,
            ),
            dac.Input(
                id="input-focus-target",
                defaultValue="Ant Design love you!",
                **data_props,
            ),
        ],
        vertical=True,
        className="w-full",
    )


def semantic_style():
    class_names = {"root": "input-semantic-root"}
    return dac.Flex(
        [
            dac.Input(
                classNames=class_names,
                styles={"root": {"borderColor": "#696fc7"}},
                placeholder="对象样式",
            ),
            dac.Input(
                classNames=class_names,
                styles={"function": "input.semanticStyles"},
                placeholder="函数样式",
            ),
            dac.TextAreaInput(
                classNames=class_names,
                styles={"function": "input.textAreaStyles"},
                value="TextArea",
                showCount=True,
            ),
            dac.PasswordInput(
                classNames=class_names,
                styles={"function": "input.passwordStyles"},
                value="Password",
            ),
            dac.OTPInput(
                classNames=class_names,
                styles={"function": "input.otpStyles"},
                value="",
                length=6,
                separator="*",
            ),
            dac.SearchInput(
                classNames=class_names,
                styles={"function": "input.searchStyles"},
                placeholder="搜索",
                value="",
            ),
        ],
        vertical=True,
        gap="large",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Input(
                id="input-state-basic",
                value="",
                persistence=True,
                persisted_props=["value"],
                persistence_type="local",
                placeholder="输入后按回车或移出焦点",
            ),
            dac.OTPInput(
                id="input-state-otp",
                value="",
                inputValues=[],
                length=4,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            json.dumps(
                                {
                                    "value": "",
                                    "n_submit": 0,
                                    "n_blur": 0,
                                    "otpValue": "",
                                    "inputValues": [],
                                },
                                ensure_ascii=False,
                                indent=2,
                            ),
                            id="input-state-output",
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


INPUT_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.input = dacfuncs.input || {};

dacfuncs.input.otpUppercase = function (value) {
    return String(value || "").toUpperCase();
};

dacfuncs.input.otpSeparator = function (index) {
    return React.createElement(
        "span",
        { style: { color: index % 2 ? "var(--ant-color-error)" : "var(--ant-color-primary)" } },
        "—"
    );
};

dacfuncs.input.countStrategy = function (value) {
    return Array.from(value || "").length;
};

dacfuncs.input.countClip = function (value, config) {
    return Array.from(value || "").slice(0, config.max).join("");
};

dacfuncs.input.semanticStyles = function () {
    return {
        root: {
            borderColor: "#696fc7",
            boxShadow: "0 0 0 3px color-mix(in srgb, #696fc7 25%, transparent)"
        }
    };
};

dacfuncs.input.textAreaStyles = function (info) {
    return info && info.props && info.props.showCount
        ? {
              root: { borderColor: "#52c41a" },
              textarea: { resize: "none" },
              count: { color: "#52c41a" }
          }
        : {};
};

dacfuncs.input.passwordStyles = function () {
    return { root: { borderColor: "#fa8c16" } };
};

dacfuncs.input.otpStyles = function () {
    return {
        root: { borderWidth: 0 },
        input: { borderColor: "#597ef7", width: 32 }
    };
};

dacfuncs.input.searchStyles = function () {
    return {
        root: { color: "#1677ff", borderWidth: 0 },
        input: { color: "#1677ff", borderColor: "#1677ff" },
        button: {
            root: { color: "#1677ff", borderColor: "#1677ff" },
            icon: { color: "#1677ff" }
        }
    };
};
"""

SEARCH_CALLBACK = """
@app.callback(
    Output("input-search-output", "code"),
    Input("input-search-basic", "searchValue"),
    Input("input-search-clear", "searchValue"),
    Input("input-search-addon", "searchValue"),
    Input("input-search-button", "searchValue"),
    Input("input-search-large", "searchValue"),
    State("input-search-basic", "searchValue"),
    State("input-search-basic", "searchSource"),
    State("input-search-clear", "searchValue"),
    State("input-search-clear", "searchSource"),
    State("input-search-addon", "searchValue"),
    State("input-search-addon", "searchSource"),
    State("input-search-button", "searchValue"),
    State("input-search-button", "searchSource"),
    State("input-search-large", "searchValue"),
    State("input-search-large", "searchSource"),
    prevent_initial_call=True,
)
def show_search_state(*values):
    index = {
        "input-search-basic": 0,
        "input-search-clear": 1,
        "input-search-addon": 2,
        "input-search-button": 3,
        "input-search-large": 4,
    }[ctx.triggered_id]
    searches = values[index]
    search_value, source = values[5 + index * 2 : 7 + index * 2]
    return (
        f"searchValue={search_value!r}\\n"
        f"searchSource={source!r}\\n"
        f"searchValue={searches}"
    )
"""

TOOLTIP_CALLBACK = """
@app.callback(
    Output("input-numeric-tooltip-popup", "title"),
    Input("input-numeric-tooltip", "value"),
)
def format_numeric_tooltip(value):
    if value in (None, ""):
        return "请输入数字"
    try:
        return f"{float(value):,}"
    except (TypeError, ValueError):
        return value
"""

VISIBILITY_CALLBACK = """
@app.callback(
    Output("input-password-controlled", "visible"),
    Output("input-password-toggle", "children"),
    Input("input-password-controlled", "visible"),
    Input("input-password-toggle", "n_clicks"),
    State("input-password-controlled", "visible"),
    State("usage-preferences", "data"),
    prevent_initial_call=True,
)
def control_password_visibility(_, __, visible, preferences):
    if ctx.triggered_id == "input-password-toggle":
        visible = not visible
    locale = normalize_locale(preferences)
    return visible, localize_component("隐藏" if visible else "显示", locale)
"""

FOCUS_CALLBACK = """
app.clientside_callback(
    \"\"\"
    function (start, end, all, preventScroll) {
        const target = document.getElementById("input-focus-target");
        if (!target) {
            return dash_clientside.no_update;
        }
        const trigger = dash_clientside.callback_context.triggered_id;
        if (trigger === "input-focus-prevent-scroll") {
            target.focus({preventScroll: true});
            return "prevent-scroll";
        }
        target.focus();
        const cursor = trigger === "input-focus-start"
            ? 0
            : trigger === "input-focus-end"
                ? target.value.length
                : null;
        if (cursor !== null) {
            target.setSelectionRange(cursor, cursor);
        } else {
            target.select();
        }
        return trigger;
    }
    \"\"\",
    Output("input-focus-target", "data-focus-action"),
    Input("input-focus-start", "n_clicks"),
    Input("input-focus-end", "n_clicks"),
    Input("input-focus-all", "n_clicks"),
    Input("input-focus-prevent-scroll", "n_clicks"),
    prevent_initial_call=True,
)
"""

STATE_CALLBACK = """
@app.callback(
    Output("input-state-output", "code"),
    Input("input-state-basic", "value"),
    Input("input-state-basic", "value"),
    Input("input-state-basic", "n_submit"),
    Input("input-state-basic", "n_blur"),
    Input("input-state-otp", "value"),
    Input("input-state-otp", "inputValues"),
    Input("input-state-otp", "value"),
)
def show_input_state(value, value, n_submit, n_blur, otp_value, input_values, otp_changes):
    return json.dumps(
        {
            "value": value,
            "value": value,
            "n_submit": n_submit,
            "n_blur": n_blur,
            "otpValue": otp_value,
            "inputValues": input_values,
            "otpChanges": otp_changes,
        },
        ensure_ascii=False,
        indent=2,
    )
"""

DEMOS = (
    DemoSpec("input-basic", "input", "基本使用", "基础输入框。", basic),
    DemoSpec("input-size", "input", "三种大小", "展示大、默认和小尺寸。", sizes),
    DemoSpec("input-variant", "input", "形态变体", "展示四种输入框形态。", variants),
    DemoSpec("input-compact", "input", "紧凑模式", "通过 CompactSpace 组合相关控件。", compact, wide=True),
    DemoSpec(
        "input-search",
        "input",
        "搜索框",
        "搜索动作通过 searchValue、searchSource 和 searchValue 暴露给 Dash。",
        search,
        python_callback=SEARCH_CALLBACK,
        wide=True,
    ),
    DemoSpec("input-search-loading", "input", "搜索框加载中", "展示搜索按钮的加载状态。", search_loading),
    DemoSpec("input-textarea", "input", "文本域", "用于多行文本输入。", text_area),
    DemoSpec(
        "input-textarea-autosize",
        "input",
        "适应文本高度",
        "通过 autoSize 自动调整文本域高度。",
        auto_size_text_area,
    ),
    DemoSpec(
        "input-otp",
        "input",
        "一次性密码框",
        "展示格式化、长度、掩码、变体和分隔符。",
        otp,
        javascript=INPUT_JS,
        wide=True,
    ),
    DemoSpec(
        "input-tooltip",
        "input",
        "输入时格式化展示",
        "聚焦数字输入框时通过 Tooltip 展示格式化结果。",
        numeric_tooltip,
        python_callback=TOOLTIP_CALLBACK,
    ),
    DemoSpec("input-prefix-suffix", "input", "前缀和后缀", "在输入框内部添加前缀或后缀。", prefix_suffix),
    DemoSpec(
        "input-password",
        "input",
        "密码框",
        "支持默认、受控显隐和禁用状态。",
        password,
        python_callback=VISIBILITY_CALLBACK,
    ),
    DemoSpec("input-clear", "input", "带移除图标", "点击清除图标删除全部内容。", allow_clear),
    DemoSpec("input-count", "input", "带字数提示", "展示输入框和文本域的字符计数。", show_count),
    DemoSpec(
        "input-advanced-count",
        "input",
        "定制计数能力",
        "自定义 Unicode 字符计数和超限截断策略。",
        advanced_count,
        javascript=INPUT_JS,
    ),
    DemoSpec("input-status", "input", "自定义状态", "展示错误和警告状态。", statuses),
    DemoSpec(
        "input-focus",
        "input",
        "聚焦",
        "通过浏览器端回调控制焦点和光标位置。",
        focus,
        python_callback=FOCUS_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "input-style-class",
        "input",
        "自定义语义结构的样式和类",
        "通过对象或函数定制五种输入组件的语义结构。",
        semantic_style,
        javascript=INPUT_JS,
        wide=True,
    ),
    DemoSpec(
        "input-dash-state",
        "input",
        "Dash 状态回调",
        "区分输入值、提交、失焦和 OTP 分格输入状态。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
        wide=True,
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("input-search-output", "code"),
        prevent_initial_call=True,
        inputs={
            "basic_searches": Input("input-search-basic", "searchValue"),
            "clear_searches": Input("input-search-clear", "searchValue"),
            "addon_searches": Input("input-search-addon", "searchValue"),
            "button_searches": Input("input-search-button", "searchValue"),
            "large_searches": Input("input-search-large", "searchValue"),
            "basic_value": State("input-search-basic", "searchValue"),
            "basic_source": State("input-search-basic", "searchSource"),
            "clear_value": State("input-search-clear", "searchValue"),
            "clear_source": State("input-search-clear", "searchSource"),
            "addon_value": State("input-search-addon", "searchValue"),
            "addon_source": State("input-search-addon", "searchSource"),
            "button_value": State("input-search-button", "searchValue"),
            "button_source": State("input-search-button", "searchSource"),
            "large_value": State("input-search-large", "searchValue"),
            "large_source": State("input-search-large", "searchSource"),
        },
    )
    def show_search_state(
        basic_searches,
        clear_searches,
        addon_searches,
        button_searches,
        large_searches,
        basic_value,
        basic_source,
        clear_value,
        clear_source,
        addon_value,
        addon_source,
        button_value,
        button_source,
        large_value,
        large_source,
    ):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, str):
            return no_update
        index = {
            "input-search-basic": 0,
            "input-search-clear": 1,
            "input-search-addon": 2,
            "input-search-button": 3,
            "input-search-large": 4,
        }[triggered_id]
        searches = [basic_searches, clear_searches, addon_searches, button_searches, large_searches][index]
        search_value, source = [
            (basic_value, basic_source),
            (clear_value, clear_source),
            (addon_value, addon_source),
            (button_value, button_source),
            (large_value, large_source),
        ][index]
        return f"searchValue={search_value!r}\nsearchSource={source!r}\nn_searches={searches}"

    @app.callback(Output("input-numeric-tooltip-popup", "title"), Input("input-numeric-tooltip", "value"))
    def format_numeric_tooltip(value):
        if value in (None, ""):
            return "请输入数字"
        try:
            return f"{float(value):,}"
        except (TypeError, ValueError):
            return value

    @app.callback(
        Output("input-password-controlled", "visible"),
        Output("input-password-toggle", "children"),
        prevent_initial_call=True,
        inputs={
            "_": Input("input-password-controlled", "visible"),
            "__": Input("input-password-toggle", "n_clicks"),
            "visible": State("input-password-controlled", "visible"),
            "preferences": State("usage-preferences", "data"),
        },
    )
    def control_password_visibility(_, __, visible, preferences):
        if ctx.triggered_id == "input-password-toggle":
            visible = not visible
        locale = normalize_locale(preferences)
        return visible, localize_component("隐藏" if visible else "显示", locale)

    app.clientside_callback(
        """
        function (start, end, all, preventScroll) {
            const target = document.getElementById("input-focus-target");
            if (!target) {
                return dash_clientside.no_update;
            }
            const trigger = dash_clientside.callback_context.triggered_id;
            if (trigger === "input-focus-prevent-scroll") {
                target.focus({preventScroll: true});
                return "prevent-scroll";
            }
            target.focus();
            const cursor = trigger === "input-focus-start"
                ? 0
                : trigger === "input-focus-end"
                    ? target.value.length
                    : null;
            if (cursor !== null) {
                target.setSelectionRange(cursor, cursor);
            } else {
                target.select();
            }
            return trigger;
        }
        """,
        Output("input-focus-target", "data-focus-action"),
        Input("input-focus-start", "n_clicks"),
        Input("input-focus-end", "n_clicks"),
        Input("input-focus-all", "n_clicks"),
        Input("input-focus-prevent-scroll", "n_clicks"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("input-state-output", "code"),
        inputs={
            "value": Input("input-state-basic", "value"),
            "n_submit": Input("input-state-basic", "n_submit"),
            "n_blur": Input("input-state-basic", "n_blur"),
            "otp_value": Input("input-state-otp", "value"),
            "input_values": Input("input-state-otp", "inputValues"),
        },
    )
    def show_input_state(value, n_submit, n_blur, otp_value, input_values):
        return json.dumps(
            {
                "value": value,
                "n_submit": n_submit,
                "n_blur": n_blur,
                "otpValue": otp_value,
                "inputValues": input_values,
            },
            ensure_ascii=False,
            indent=2,
        )
