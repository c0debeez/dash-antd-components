from __future__ import annotations

import time

from dash import Input, Output, State, ctx, html

import dash_antd_components as dac

from ..spec import DemoSpec

MENTION_OPTIONS = [
    {"value": "afc163", "label": "afc163"},
    {"value": "zombieJ", "label": "zombieJ"},
    {"value": "yesmeck", "label": "yesmeck"},
]

ASYNC_USERS = [
    {
        "login": "afc163",
        "avatar": "https://github.com/afc163.png?size=40",
    },
    {
        "login": "zombieJ",
        "avatar": "https://github.com/zombieJ.png?size=40",
    },
    {
        "login": "yesmeck",
        "avatar": "https://github.com/yesmeck.png?size=40",
    },
    {
        "login": "MadCcc",
        "avatar": "https://github.com/MadCcc.png?size=40",
    },
]


def basic():
    return dac.Mentions(
        id="mentions-basic-control",
        defaultValue="@afc163",
        options=MENTION_OPTIONS,
        style={"width": "100%"},
    )


def sizes():
    return dac.Flex(
        [
            dac.Mentions(size="large", placeholder="大尺寸"),
            dac.Mentions(size="medium", placeholder="默认尺寸"),
            dac.Mentions(size="small", placeholder="小尺寸"),
        ],
        vertical=True,
        gap="medium",
    )


def variants():
    return dac.Flex(
        [
            dac.Mentions(placeholder="描边"),
            dac.Mentions(placeholder="填充", variant="filled"),
            dac.Mentions(placeholder="无边框", variant="borderless"),
            dac.Mentions(placeholder="下划线", variant="underlined"),
        ],
        vertical=True,
        gap=12,
    )


def async_loading():
    return dac.Mentions(
        id="mentions-async-control",
        options=[],
        loading=False,
        searchValue="",
        placeholder="输入 @ 后搜索用户",
        style={"width": "100%"},
    )


def form_usage():
    return dac.Flex(
        [
            dac.Form(
                [
                    dac.FormItem(
                        dac.Mentions(
                            id="mentions-form-coders",
                            options=MENTION_OPTIONS,
                            rows=1,
                        ),
                        name="coders",
                        label="核心开发者",
                        rules=[{"validator": {"function": "mentions.checkMentions"}}],
                    ),
                    dac.FormItem(
                        dac.Mentions(
                            id="mentions-form-bio",
                            options=MENTION_OPTIONS,
                            rows=3,
                            placeholder="可以使用 @ 提及用户",
                        ),
                        name="bio",
                        label="个人简介",
                        rules=[{"required": True, "message": "请输入个人简介"}],
                    ),
                    dac.FormItem(
                        dac.Space(
                            [
                                dac.Button("提交", htmlType="submit", type="primary"),
                                dac.Button("重置", id="mentions-form-reset", htmlType="button"),
                            ],
                            wrap=True,
                        ),
                        label=None,
                    ),
                ],
                id="mentions-form",
                layout="horizontal",
                labelCol={"span": 6},
                wrapperCol={"span": 16},
            ),
            dac.Prism(
                "等待提交",
                id="mentions-form-output",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def custom_prefix():
    return dac.Mentions(
        id="mentions-prefix-control",
        prefix=["@", "#"],
        options=MENTION_OPTIONS,
        searchPrefix="@",
        searchValue="",
        placeholder="输入 @ 提及用户，输入 # 提及版本",
        style={"width": "100%"},
    )


def disabled_readonly():
    return dac.Flex(
        [
            dac.Mentions(
                disabled=True,
                options=MENTION_OPTIONS,
                placeholder="禁用状态",
                style={"width": "100%"},
            ),
            dac.Mentions(
                readOnly=True,
                options=MENTION_OPTIONS,
                defaultValue="@afc163",
                placeholder="只读状态",
                style={"width": "100%"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def placement():
    return dac.Mentions(
        placement="top",
        options=MENTION_OPTIONS,
        placeholder="输入 @，建议项向上展开",
        style={"width": "100%"},
    )


def allow_clear():
    return dac.Flex(
        [
            dac.Mentions(
                id="mentions-clear-default",
                value="hello world",
                allowClear=True,
            ),
            dac.Mentions(
                id="mentions-clear-custom",
                value="hello world",
                allowClear={"clearIcon": dac.Icon(icon="CloseSquareFilled")},
            ),
            dac.Mentions(
                id="mentions-clear-rows",
                value="hello world",
                allowClear=True,
                rows=3,
            ),
        ],
        vertical=True,
        gap="medium",
    )


def auto_size():
    return dac.Mentions(
        autoSize={"minRows": 2, "maxRows": 6},
        options=MENTION_OPTIONS,
        placeholder="输入多行内容观察高度变化",
        style={"width": "100%"},
    )


def statuses():
    return dac.Flex(
        [
            dac.Mentions(defaultValue="@afc163", status="error", options=MENTION_OPTIONS),
            dac.Mentions(defaultValue="@afc163", status="warning", options=MENTION_OPTIONS),
        ],
        vertical=True,
        gap="medium",
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Mentions(
                options=MENTION_OPTIONS,
                classNames={"root": "w-[300px] border border-[var(--ant-color-primary)]"},
                styles={
                    "textarea": {
                        "fontSize": 14,
                        "resize": "vertical",
                        "fontWeight": 200,
                    }
                },
                placeholder="对象配置",
                rows=2,
            ),
            dac.Mentions(
                options=MENTION_OPTIONS,
                classNames={"root": "w-[300px]"},
                styles={"function": "mentions.semanticStyles"},
                variant="filled",
                placeholder="函数配置",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Mentions(
                id="mentions-state-control",
                value="",
                persistence=True,
                persisted_props=["value"],
                persistence_type="local",
                options=MENTION_OPTIONS,
                allowClear=True,
                searchValue="",
                searchPrefix=None,
                selectedOption=None,
                selectedPrefix=None,
                placeholder="输入 @ 并选择建议项",
                style={"width": "100%"},
            ),
            dac.Prism(
                "value=''\nsearchValue=''\nsearchPrefix=None\nselectedOption=None\n"
                "selectedPrefix=None\nn_changes=0\nn_searches=0\nn_selects=0\n"
                "n_clears=0\nn_focus=0\nn_blur=0\nn_submit=0",
                id="mentions-state-output",
                className="m-0 whitespace-pre-wrap rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
    )


MENTIONS_JS = """
window.dashAntdFunctions = window.dashAntdFunctions || {};
window.dashAntdFunctions.mentions = window.dashAntdFunctions.mentions || {};

window.dashAntdFunctions.mentions.checkMentions = function (_rule, value) {
    var mentions = (value || "").match(/@[^\\s@]+/g) || [];
    if (mentions.length >= 2) {
        return Promise.resolve();
    }
    var preferences = JSON.parse(localStorage.getItem("usage-preferences") || "null");
    var message = preferences && preferences.locale === "en-us"
        ? "Mention at least two users."
        : "请至少提及两位用户。";
    return Promise.reject(new Error(message));
};

window.dashAntdFunctions.mentions.semanticStyles = function (info) {
    if (info && info.props && info.props.variant === "filled") {
        return {
            root: { border: "1px solid var(--ant-color-purple)" },
            popup: { border: "1px solid var(--ant-color-purple)" }
        };
    }
    return {};
};
"""

ASYNC_CALLBACK = """
@app.callback(
    Output("mentions-async-control", "options"),
    Input("mentions-async-control", "n_searches"),
    State("mentions-async-control", "searchValue"),
    prevent_initial_call=True,
    running=[(Output("mentions-async-control", "loading"), True, False)],
)
def load_mention_users(_, query):
    if not query:
        return []
    time.sleep(0.35)
    query = query.casefold()
    return [
        {
            "value": user["login"],
            "label": dac.Flex(
                [
                    dac.Avatar(src=user["avatar"], size=20),
                    html.Span(user["login"]),
                ],
                align="center",
                gap="small",
            ),
        }
        for user in ASYNC_USERS
        if query in user["login"].casefold()
    ]
"""

FORM_CALLBACK = """
@app.callback(
    Output("mentions-form-output", "code"),
    Input("mentions-form", "n_submits"),
    Input("mentions-form", "n_finish_failed"),
    State("mentions-form", "values"),
    State("mentions-form", "errorFields"),
    prevent_initial_call=True,
)
def show_mention_form_result(n_submits, _, values, errors):
    if ctx.triggered_id == "mentions-form" and n_submits:
        return f"提交成功：{values!r}"
    return f"校验失败：{errors!r}"


@app.callback(
    Output("mentions-form-coders", "value"),
    Output("mentions-form-bio", "value"),
    Input("mentions-form-reset", "n_clicks"),
    prevent_initial_call=True,
)
def reset_mention_form(_):
    return "", ""
"""

PREFIX_CALLBACK = """
@app.callback(
    Output("mentions-prefix-control", "options"),
    Input("mentions-prefix-control", "n_searches"),
    State("mentions-prefix-control", "searchPrefix"),
)
def update_mention_prefix_options(_, prefix):
    values = {
        "@": ["afc163", "zombieJ", "yesmeck"],
        "#": ["1.0", "2.0", "3.0"],
    }.get(prefix, [])
    return [{"value": value, "label": value} for value in values]
"""

CLEAR_CALLBACK = """
@app.callback(
    Output("mentions-clear-default", "value"),
    Output("mentions-clear-custom", "value"),
    Output("mentions-clear-rows", "value"),
    Input("mentions-clear-default", "n_changes"),
    Input("mentions-clear-custom", "n_changes"),
    Input("mentions-clear-rows", "n_changes"),
    State("mentions-clear-default", "value"),
    State("mentions-clear-custom", "value"),
    State("mentions-clear-rows", "value"),
    prevent_initial_call=True,
)
def synchronize_clearable_mentions(_, __, ___, default_value, custom_value, rows_value):
    values = {
        "mentions-clear-default": default_value,
        "mentions-clear-custom": custom_value,
        "mentions-clear-rows": rows_value,
    }
    value = values[ctx.triggered_id]
    return value, value, value
"""

STATE_CALLBACK = """
@app.callback(
    Output("mentions-state-output", "code"),
    Input("mentions-state-control", "value"),
    Input("mentions-state-control", "searchValue"),
    Input("mentions-state-control", "searchPrefix"),
    Input("mentions-state-control", "selectedOption"),
    Input("mentions-state-control", "selectedPrefix"),
    Input("mentions-state-control", "n_changes"),
    Input("mentions-state-control", "n_searches"),
    Input("mentions-state-control", "n_selects"),
    Input("mentions-state-control", "n_clears"),
    Input("mentions-state-control", "n_focus"),
    Input("mentions-state-control", "n_blur"),
    Input("mentions-state-control", "n_submit"),
)
def show_mention_state(
    value,
    search_value,
    search_prefix,
    selected_option,
    selected_prefix,
    n_changes,
    n_searches,
    n_selects,
    n_clears,
    n_focus,
    n_blur,
    n_submit,
):
    return (
        f"value={value!r}\\n"
        f"searchValue={search_value!r}\\n"
        f"searchPrefix={search_prefix!r}\\n"
        f"selectedOption={selected_option!r}\\n"
        f"selectedPrefix={selected_prefix!r}\\n"
        f"n_changes={n_changes}\\n"
        f"n_searches={n_searches}\\n"
        f"n_selects={n_selects}\\n"
        f"n_clears={n_clears}\\n"
        f"n_focus={n_focus}\\n"
        f"n_blur={n_blur}\\n"
        f"n_submit={n_submit}"
    )
"""

DEMOS = (
    DemoSpec("mentions-basic", "mentions", "基本使用", "输入 @ 后选择要提及的用户。", basic),
    DemoSpec("mentions-size", "mentions", "尺寸", "通过 size 配置输入框尺寸。", sizes),
    DemoSpec("mentions-variant", "mentions", "形态变体", "展示四种输入框形态。", variants),
    DemoSpec(
        "mentions-async",
        "mentions",
        "异步加载",
        "搜索事件触发 Dash 回调，并在加载期间显示加载状态。",
        async_loading,
        python_callback=ASYNC_CALLBACK,
    ),
    DemoSpec(
        "mentions-form",
        "mentions",
        "配合 Form 使用",
        "通过自定义校验函数要求至少提及两位用户。",
        form_usage,
        javascript=MENTIONS_JS,
        python_callback=FORM_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "mentions-prefix",
        "mentions",
        "自定义触发字符",
        "根据 @ 和 # 分别提供用户与版本建议。",
        custom_prefix,
        python_callback=PREFIX_CALLBACK,
    ),
    DemoSpec(
        "mentions-readonly",
        "mentions",
        "无效或只读",
        "展示 disabled 和 readOnly 状态。",
        disabled_readonly,
    ),
    DemoSpec("mentions-placement", "mentions", "向上展开", "通过 placement='top' 向上展开建议。", placement),
    DemoSpec(
        "mentions-clear",
        "mentions",
        "带移除图标",
        "展示默认和自定义清除图标，并同步受控值。",
        allow_clear,
        python_callback=CLEAR_CALLBACK,
    ),
    DemoSpec("mentions-auto-size", "mentions", "自动大小", "根据内容在指定行数范围内调整高度。", auto_size),
    DemoSpec("mentions-status", "mentions", "自定义状态", "展示错误和警告校验状态。", statuses),
    DemoSpec(
        "mentions-style-class",
        "mentions",
        "自定义语义结构的样式和类",
        "通过对象或函数配置 root、textarea 和 popup。",
        semantic_style,
        javascript=MENTIONS_JS,
    ),
    DemoSpec(
        "mentions-dash-state",
        "mentions",
        "Dash 状态回调",
        "区分文本变化、搜索、选择、清除、聚焦、失焦和回车事件。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
        wide=True,
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("mentions-async-control", "options"),
        Input("mentions-async-control", "n_searches"),
        State("mentions-async-control", "searchValue"),
        prevent_initial_call=True,
        running=[(Output("mentions-async-control", "loading"), True, False)],
    )
    def load_mention_users(_, query):
        if not query:
            return []
        time.sleep(0.35)
        query = query.casefold()
        return [
            {
                "value": user["login"],
                "label": dac.Flex(
                    [
                        dac.Avatar(src=user["avatar"], size=20),
                        html.Span(user["login"]),
                    ],
                    align="center",
                    gap="small",
                ),
            }
            for user in ASYNC_USERS
            if query in user["login"].casefold()
        ]

    @app.callback(
        Output("mentions-form-output", "code"),
        Input("mentions-form", "n_submits"),
        Input("mentions-form", "n_finish_failed"),
        State("mentions-form", "values"),
        State("mentions-form", "errorFields"),
        prevent_initial_call=True,
    )
    def show_mention_form_result(n_submits, _, values, errors):
        if ctx.triggered_id == "mentions-form" and n_submits:
            return f"提交成功：{values!r}"
        return f"校验失败：{errors!r}"

    @app.callback(
        Output("mentions-form-coders", "value"),
        Output("mentions-form-bio", "value"),
        Input("mentions-form-reset", "n_clicks"),
        prevent_initial_call=True,
    )
    def reset_mention_form(_):
        return "", ""

    @app.callback(
        Output("mentions-prefix-control", "options"),
        Input("mentions-prefix-control", "n_searches"),
        State("mentions-prefix-control", "searchPrefix"),
    )
    def update_mention_prefix_options(_, prefix):
        values = {
            "@": ["afc163", "zombieJ", "yesmeck"],
            "#": ["1.0", "2.0", "3.0"],
        }.get(prefix, [])
        return [{"value": value, "label": value} for value in values]

    @app.callback(
        Output("mentions-clear-default", "value"),
        Output("mentions-clear-custom", "value"),
        Output("mentions-clear-rows", "value"),
        Input("mentions-clear-default", "n_changes"),
        Input("mentions-clear-custom", "n_changes"),
        Input("mentions-clear-rows", "n_changes"),
        State("mentions-clear-default", "value"),
        State("mentions-clear-custom", "value"),
        State("mentions-clear-rows", "value"),
        prevent_initial_call=True,
    )
    def synchronize_clearable_mentions(_, __, ___, default_value, custom_value, rows_value):
        values = {
            "mentions-clear-default": default_value,
            "mentions-clear-custom": custom_value,
            "mentions-clear-rows": rows_value,
        }
        value = values[ctx.triggered_id]
        return value, value, value

    @app.callback(
        Output("mentions-state-output", "code"),
        Input("mentions-state-control", "value"),
        Input("mentions-state-control", "searchValue"),
        Input("mentions-state-control", "searchPrefix"),
        Input("mentions-state-control", "selectedOption"),
        Input("mentions-state-control", "selectedPrefix"),
        Input("mentions-state-control", "n_changes"),
        Input("mentions-state-control", "n_searches"),
        Input("mentions-state-control", "n_selects"),
        Input("mentions-state-control", "n_clears"),
        Input("mentions-state-control", "n_focus"),
        Input("mentions-state-control", "n_blur"),
        Input("mentions-state-control", "n_submit"),
    )
    def show_mention_state(
        value,
        search_value,
        search_prefix,
        selected_option,
        selected_prefix,
        n_changes,
        n_searches,
        n_selects,
        n_clears,
        n_focus,
        n_blur,
        n_submit,
    ):
        return (
            f"value={value!r}\n"
            f"searchValue={search_value!r}\n"
            f"searchPrefix={search_prefix!r}\n"
            f"selectedOption={selected_option!r}\n"
            f"selectedPrefix={selected_prefix!r}\n"
            f"n_changes={n_changes}\n"
            f"n_searches={n_searches}\n"
            f"n_selects={n_selects}\n"
            f"n_clears={n_clears}\n"
            f"n_focus={n_focus}\n"
            f"n_blur={n_blur}\n"
            f"n_submit={n_submit}"
        )
