from __future__ import annotations

from typing import Any, Literal

from dash import MATCH, Input, Output, State, html

import dash_antd_components as dac

from ..spec import DemoSpec


def _repeat_options(search_text):
    if not search_text:
        return []
    return [{"value": search_text * repeat} for repeat in range(1, 4)]


def _repeat_id(example, index):
    return {"type": f"auto-complete-{example}", "index": index}


def basic():
    return dac.Flex(
        [
            dac.AutoComplete(
                id=_repeat_id("basic", 0),
                options=[],
                style={"width": 200},
                placeholder="请输入",
            ),
            dac.AutoComplete(
                id=_repeat_id("basic", 1),
                value="",
                options=[],
                style={"width": 200},
                placeholder="受控模式",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def custom_options():
    return dac.AutoComplete(
        id="auto-complete-email",
        options=[],
        style={"width": 200},
        placeholder="请输入",
    )


def custom_input():
    return dac.AutoComplete(
        dac.TextAreaInput(
            placeholder="请输入",
            className="custom",
            style={"height": 50},
        ),
        id=_repeat_id("custom-input", 0),
        options=[],
        style={"width": 200},
    )


def case_insensitive():
    return dac.AutoComplete(
        options=[
            {"value": "Burns Bay Road"},
            {"value": "Downing Street"},
            {"value": "Wall Street"},
        ],
        showSearch={"filterOption": {"function": "autoComplete.caseInsensitive"}},
        style={"width": 200},
        placeholder="尝试输入 b",
    )


def _category_title(title):
    return dac.Flex(
        [
            title,
            dac.Link("更多", href="https://www.google.com/search?q=antd", target="_blank"),
        ],
        align="center",
        justify="space-between",
    )


def _category_option(title, count):
    return {
        "value": title,
        "label": dac.Flex(
            [
                title,
                html.Span([dac.Icon(icon="user-outlined"), f" {count}"]),
            ],
            align="center",
            justify="space-between",
        ),
    }


def certain_category():
    return dac.AutoComplete(
        dac.SearchInput(
            id="auto-complete-certain-input",
            size="large",
            placeholder="请输入",
        ),
        id="auto-complete-certain",
        classNames={"popup": {"root": "auto-complete-category-popup"}},
        popupMatchSelectWidth=500,
        style={"width": 250},
        styles={"popup": {"list": {"maxHeight": 300}}},
        options=[
            {
                "label": _category_title("组件库"),
                "options": [
                    _category_option("AntDesign", 10000),
                    _category_option("AntDesign UI", 10600),
                ],
            },
            {
                "label": _category_title("解决方案"),
                "options": [
                    _category_option("AntDesign UI FAQ", 60100),
                    _category_option("AntDesign FAQ", 30010),
                ],
            },
            {
                "label": _category_title("文章"),
                "options": [_category_option("AntDesign 设计语言", 100000)],
            },
        ],
    )


def uncertain_category():
    return dac.AutoComplete(
        dac.SearchInput(size="large", placeholder="请输入", enterButton=True),
        id="auto-complete-uncertain",
        popupMatchSelectWidth=True,
        style={"width": 300, "maxWidth": "100%"},
        options=[],
    )


def status():
    return dac.Flex(
        [
            dac.AutoComplete(
                id=_repeat_id("status", "error"),
                options=[],
                status="error",
                placeholder="错误状态",
                style={"width": 200},
            ),
            dac.AutoComplete(
                id=_repeat_id("status", "warning"),
                options=[],
                status="warning",
                placeholder="警告状态",
                style={"width": 200},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def variants():
    variants: tuple[
        tuple[Literal["outlined", "filled", "borderless", "underlined"], str],
        ...,
    ] = (
        ("outlined", "描边"),
        ("filled", "填充"),
        ("borderless", "无边框"),
        ("underlined", "下划线"),
    )
    return dac.Flex(
        [
            dac.AutoComplete(
                id=_repeat_id("variant", variant),
                options=[],
                variant=variant,
                placeholder=label,
                style={"width": 200},
            )
            for variant, label in variants
        ],
        vertical=True,
        gap=12,
    )


def custom_clear():
    return dac.Flex(
        [
            dac.AutoComplete(
                id=_repeat_id("clear", 0),
                options=[],
                allowClear=False,
                placeholder="不可清除",
                style={"width": 200},
            ),
            dac.AutoComplete(
                id=_repeat_id("clear", 1),
                options=[],
                allowClear={"clearIcon": dac.Icon(icon="close-square-filled")},
                placeholder="自定义清除图标",
                style={"width": 200},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def semantic_style():
    options = [
        {"value": "Burnaby"},
        {"value": "Seattle"},
        {"value": "Los Angeles"},
        {"value": "San Francisco"},
        {"value": "Meet student"},
    ]
    shared: dict[str, Any] = {
        "options": options,
        "classNames": {"root": "rounded"},
        "style": {"width": 200},
    }
    return dac.Flex(
        [
            dac.AutoComplete(
                **shared,
                placeholder="对象样式",
                styles={
                    "popup": {
                        "root": {
                            "borderWidth": 1,
                            "borderColor": "var(--ant-color-primary)",
                        },
                        "list": {"backgroundColor": "var(--ant-color-bg-elevated)"},
                        "listItem": {"color": "var(--ant-color-text)"},
                    }
                },
            ),
            dac.AutoComplete(
                **shared,
                variant="filled",
                placeholder="函数样式",
                styles={"function": "autoComplete.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.AutoComplete(
                id="auto-complete-state",
                value="",
                options=[
                    {"value": "Burns Bay Road"},
                    {"value": "Downing Street"},
                    {"value": "Wall Street"},
                ],
                searchValue="",
                selectedValue=None,
                style={"width": 260, "maxWidth": "100%"},
                placeholder="输入或选择一个地址",
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            id="auto-complete-state-output",
                            className="m-0 whitespace-pre-wrap rounded bg-[var(--ant-color-fill-quaternary)] p-4",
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


AUTO_COMPLETE_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.autoComplete = dacfuncs.autoComplete || {};

dacfuncs.autoComplete.caseInsensitive = function (inputValue, option) {
    return String(option?.value || "").toUpperCase().includes(String(inputValue || "").toUpperCase());
};

dacfuncs.autoComplete.semanticStyles = function (info) {
    if (info?.props?.variant === "filled") {
        return {
            popup: {
                root: {
                    borderWidth: 1,
                    borderColor: "var(--ant-color-border)"
                },
                list: { backgroundColor: "var(--ant-color-bg-elevated)" },
                listItem: { color: "var(--ant-color-text)" }
            }
        };
    }
    return {};
};"""

REPEAT_HELPER = """def _repeat_options(search_text):
    if not search_text:
        return []
    return [{"value": search_text * repeat} for repeat in range(1, 4)]
"""

REPEAT_CALLBACK = (
    REPEAT_HELPER
    + """

@app.callback(
    Output({"type": "auto-complete-basic", "index": MATCH}, "options"),
    Input({"type": "auto-complete-basic", "index": MATCH}, "searchValue"),
    prevent_initial_call=True,
)
def update_basic_options(search_text):
    return _repeat_options(search_text)
"""
)

EMAIL_CALLBACK = """@app.callback(
    Output("auto-complete-email", "options"),
    Input("auto-complete-email", "searchValue"),
    prevent_initial_call=True,
)
def update_email_options(value):
    if not value or "@" in value:
        return []
    return [
        {"label": f"{value}@{domain}", "value": f"{value}@{domain}"}
        for domain in ("gmail.com", "163.com", "qq.com")
    ]
"""

CUSTOM_INPUT_CALLBACK = (
    REPEAT_HELPER
    + """

@app.callback(
    Output({"type": "auto-complete-custom-input", "index": MATCH}, "options"),
    Input({"type": "auto-complete-custom-input", "index": MATCH}, "searchValue"),
    prevent_initial_call=True,
)
def update_custom_input_options(search_text):
    return _repeat_options(search_text)
"""
)

CERTAIN_CALLBACK = """@app.callback(
    Output("auto-complete-certain-input", "value"),
    Input("auto-complete-certain", "selectedValue"),
    prevent_initial_call=True,
)
def sync_certain_category_value(selected_value):
    return selected_value
"""

UNCERTAIN_CALLBACK = """@app.callback(
    Output("auto-complete-uncertain", "options"),
    Input("auto-complete-uncertain", "searchValue"),
    State("usage-preferences", "data"),
    prevent_initial_call=True,
)
def update_uncertain_options(query, preferences):
    if not query:
        return []
    is_english = (preferences or {}).get("locale") == "en-us"
    return [
        {
            "value": f"{query}{index}",
            "label": dac.Flex(
                [
                    html.Span(
                        [
                            "Found " if is_english else "在 ",
                            query,
                            " on " if is_english else " 中找到 ",
                            dac.Link(
                                f"{query}{index}",
                                href=f"https://s.taobao.com/search?q={query}",
                                target="_blank",
                            ),
                        ]
                    ),
                    html.Span(
                        f"{100 + index * 23} results"
                        if is_english
                        else f"{100 + index * 23} 条结果"
                    ),
                ],
                justify="space-between",
            ),
        }
        for index in range(3)
    ]
"""

STATUS_CALLBACK = (
    REPEAT_HELPER
    + """

@app.callback(
    Output({"type": "auto-complete-status", "index": MATCH}, "options"),
    Input({"type": "auto-complete-status", "index": MATCH}, "searchValue"),
    prevent_initial_call=True,
)
def update_status_options(search_text):
    return _repeat_options(search_text)
"""
)

VARIANT_CALLBACK = (
    REPEAT_HELPER
    + """

@app.callback(
    Output({"type": "auto-complete-variant", "index": MATCH}, "options"),
    Input({"type": "auto-complete-variant", "index": MATCH}, "searchValue"),
    prevent_initial_call=True,
)
def update_variant_options(search_text):
    return _repeat_options(search_text)
"""
)

CLEAR_CALLBACK = (
    REPEAT_HELPER
    + """

@app.callback(
    Output({"type": "auto-complete-clear", "index": MATCH}, "options"),
    Input({"type": "auto-complete-clear", "index": MATCH}, "searchValue"),
    prevent_initial_call=True,
)
def update_clear_options(search_text):
    return _repeat_options(search_text)
"""
)

STATE_CALLBACK = """@app.callback(
    Output("auto-complete-state-output", "code"),
    Input("auto-complete-state", "value"),
    Input("auto-complete-state", "searchValue"),
    Input("auto-complete-state", "selectedValue"),
    Input("auto-complete-state", "value"),
    Input("auto-complete-state", "searchValue"),
    Input("auto-complete-state", "selectedValue"),
)
def show_auto_complete_state(value, search_value, selected_value, value, searchValue, selectedValue):
    return (
        f"value={value!r}\\n"
        f"searchValue={search_value!r}, searchValue={searchValue}\\n"
        f"selectedValue={selected_value!r}, selectedValue={selectedValue}\\n"
        f"value={value}"
    )
"""

DEMOS = (
    DemoSpec(
        "auto-complete-basic",
        "auto-complete",
        "基本使用",
        "使用 options 提供输入建议，并展示受控 value",
        basic,
        python_callback=REPEAT_CALLBACK,
    ),
    DemoSpec(
        "auto-complete-options",
        "auto-complete",
        "自定义选项",
        "根据输入内容生成邮箱地址建议",
        custom_options,
        python_callback=EMAIL_CALLBACK,
    ),
    DemoSpec(
        "auto-complete-custom-input",
        "auto-complete",
        "自定义输入组件",
        "通过 children 使用 TextAreaInput",
        custom_input,
        python_callback=CUSTOM_INPUT_CALLBACK,
    ),
    DemoSpec(
        "auto-complete-case-insensitive",
        "auto-complete",
        "不区分大小写",
        "通过 showSearch.filterOption 使用命名浏览器函数筛选",
        case_insensitive,
        javascript=AUTO_COMPLETE_JS,
    ),
    DemoSpec(
        "auto-complete-certain-category",
        "auto-complete",
        "查询模式 - 确定类目",
        "使用分组选项展示确定类目的查询结果",
        certain_category,
        python_callback=CERTAIN_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "auto-complete-uncertain-category",
        "auto-complete",
        "查询模式 - 不确定类目",
        "搜索时动态生成带附加信息的建议项",
        uncertain_category,
        python_callback=UNCERTAIN_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "auto-complete-status",
        "auto-complete",
        "自定义状态",
        "使用 status 设置错误或警告状态",
        status,
        python_callback=STATUS_CALLBACK,
    ),
    DemoSpec(
        "auto-complete-variant",
        "auto-complete",
        "多种形态",
        "展示描边、填充、无边框和下划线形态",
        variants,
        python_callback=VARIANT_CALLBACK,
    ),
    DemoSpec(
        "auto-complete-clear",
        "auto-complete",
        "自定义清除按钮",
        "通过 allowClear 控制或自定义清除图标",
        custom_clear,
        python_callback=CLEAR_CALLBACK,
    ),
    DemoSpec(
        "auto-complete-style-class",
        "auto-complete",
        "自定义语义结构的样式和类",
        "通过 classNames 和 styles 定制语义结构",
        semantic_style,
        javascript=AUTO_COMPLETE_JS,
    ),
    DemoSpec(
        "auto-complete-dash-state",
        "auto-complete",
        "Dash 状态回调",
        "区分输入值、搜索事件和选项选择事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def _register_certain_category_callback(app):
    @app.callback(
        Output("auto-complete-certain-input", "value"),
        Input("auto-complete-certain", "selectedValue"),
        prevent_initial_call=True,
    )
    def sync_certain_category_value(selected_value):
        return selected_value


def register_callbacks(app):
    _register_certain_category_callback(app)

    @app.callback(
        Output({"type": "auto-complete-basic", "index": MATCH}, "options"),
        Input({"type": "auto-complete-basic", "index": MATCH}, "searchValue"),
        prevent_initial_call=True,
    )
    def update_basic_options(search_text):
        return _repeat_options(search_text)

    @app.callback(
        Output("auto-complete-email", "options"),
        Input("auto-complete-email", "searchValue"),
        prevent_initial_call=True,
    )
    def update_email_options(value):
        if not value or "@" in value:
            return []
        return [{"label": f"{value}@{domain}", "value": f"{value}@{domain}"} for domain in ("gmail.com", "163.com", "qq.com")]

    @app.callback(
        Output({"type": "auto-complete-custom-input", "index": MATCH}, "options"),
        Input({"type": "auto-complete-custom-input", "index": MATCH}, "searchValue"),
        prevent_initial_call=True,
    )
    def update_custom_input_options(search_text):
        return _repeat_options(search_text)

    @app.callback(
        Output("auto-complete-uncertain", "options"),
        Input("auto-complete-uncertain", "searchValue"),
        State("usage-preferences", "data"),
        prevent_initial_call=True,
    )
    def update_uncertain_options(query, preferences):
        if not query:
            return []
        is_english = (preferences or {}).get("locale") == "en-us"
        return [
            {
                "value": f"{query}{index}",
                "label": dac.Flex(
                    [
                        html.Span(
                            [
                                "Found " if is_english else "在 ",
                                query,
                                " on " if is_english else " 中找到 ",
                                dac.Link(
                                    f"{query}{index}",
                                    href=f"https://s.taobao.com/search?q={query}",
                                    target="_blank",
                                ),
                            ]
                        ),
                        html.Span(f"{100 + index * 23} results" if is_english else f"{100 + index * 23} 条结果"),
                    ],
                    justify="space-between",
                ),
            }
            for index in range(3)
        ]

    for example in ("status", "variant", "clear"):

        @app.callback(
            Output({"type": f"auto-complete-{example}", "index": MATCH}, "options"),
            Input({"type": f"auto-complete-{example}", "index": MATCH}, "searchValue"),
            prevent_initial_call=True,
        )
        def update_repeat_options(search_text):
            return _repeat_options(search_text)

    @app.callback(
        Output("auto-complete-state-output", "code"),
        inputs={
            "value": Input("auto-complete-state", "value"),
            "search_value": Input("auto-complete-state", "searchValue"),
            "selected_value": Input("auto-complete-state", "selectedValue"),
        },
    )
    def show_auto_complete_state(value, search_value, selected_value):
        return f"value={value!r}\nsearchValue={search_value!r}\nselectedValue={selected_value!r}"
