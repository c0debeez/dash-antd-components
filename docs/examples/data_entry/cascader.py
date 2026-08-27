from __future__ import annotations

import time
from typing import Any

from dash import Input, Output, State, html, no_update

import dash_antd_components as dac

from ..spec import DemoSpec

OPTIONS: list[dict[str, Any]] = [
    {
        "value": "zhejiang",
        "label": "浙江",
        "children": [
            {
                "value": "hangzhou",
                "label": "杭州",
                "children": [
                    {
                        "value": "xihu",
                        "label": "西湖",
                    }
                ],
            }
        ],
    },
    {
        "value": "jiangsu",
        "label": "江苏",
        "children": [
            {
                "value": "nanjing",
                "label": "南京",
                "children": [
                    {
                        "value": "zhonghuamen",
                        "label": "中华门",
                    }
                ],
            }
        ],
    },
]

MULTIPLE_OPTIONS: list[dict[str, Any]] = [
    {
        "label": "灯光",
        "value": "light",
        "children": [{"label": f"编号 {index}", "value": index} for index in range(20)],
    },
    {
        "label": "竹子",
        "value": "bamboo",
        "children": [
            {
                "label": "小号",
                "value": "little",
                "children": [
                    {
                        "label": "玩具鱼",
                        "value": "fish",
                        "disableCheckbox": True,
                    },
                    {"label": "玩具卡片", "value": "cards"},
                    {"label": "玩具鸟", "value": "bird"},
                ],
            }
        ],
    },
]


def basic():
    return dac.Cascader(
        options=OPTIONS,
        placeholder="请选择",
        style={"width": 240},
    )


def default_value():
    return dac.Cascader(
        defaultValue=["zhejiang", "hangzhou", "xihu"],
        options=OPTIONS,
        style={"width": 240},
    )


def custom_trigger():
    return html.Span(
        [
            html.Span("未选择", id="cascader-custom-trigger-text"),
            "\u00a0",
            dac.Cascader(
                dac.Link("切换城市"),
                id="cascader-custom-trigger",
                value=None,
                options=OPTIONS,
            ),
        ]
    )


def hover():
    return dac.Cascader(
        options=OPTIONS,
        expandTrigger="hover",
        displayRender={"function": "cascader.lastLabel"},
        style={"width": 240},
    )


def disabled_option():
    options = [
        OPTIONS[0],
        {
            **OPTIONS[1],
            "disabled": True,
        },
    ]
    return dac.Cascader(options=options, style={"width": 240})


def change_on_select():
    return dac.Cascader(
        options=OPTIONS,
        changeOnSelect=True,
        style={"width": 240},
    )


def multiple():
    return dac.Cascader(
        options=MULTIPLE_OPTIONS,
        multiple=True,
        maxTagCount="responsive",
        style={"width": "100%"},
    )


def checked_strategy():
    options = [
        MULTIPLE_OPTIONS[0],
        {
            **MULTIPLE_OPTIONS[1],
            "children": [
                {
                    **MULTIPLE_OPTIONS[1]["children"][0],
                    "children": [
                        {"label": "玩具鱼", "value": "fish"},
                        {"label": "玩具卡片", "value": "cards"},
                        {"label": "玩具鸟", "value": "bird"},
                    ],
                }
            ],
        },
    ]
    return dac.Flex(
        [
            dac.Cascader(
                options=options,
                multiple=True,
                maxTagCount="responsive",
                showCheckedStrategy="SHOW_CHILD",
                defaultValue=[
                    ["bamboo", "little", "fish"],
                    ["bamboo", "little", "cards"],
                    ["bamboo", "little", "bird"],
                ],
                style={"width": "100%"},
            ),
            dac.Cascader(
                options=options,
                multiple=True,
                maxTagCount="responsive",
                defaultValue=[["bamboo"]],
                style={"width": "100%"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def sizes():
    return dac.Flex(
        [dac.Cascader(size=size, options=OPTIONS, style={"width": 240}) for size in ("large", "medium", "small")],
        vertical=True,
        gap="medium",
    )


def custom_render():
    options = [
        {
            **OPTIONS[0],
            "children": [
                {
                    **OPTIONS[0]["children"][0],
                    "children": [
                        {
                            **OPTIONS[0]["children"][0]["children"][0],
                            "code": 752100,
                        }
                    ],
                }
            ],
        },
        {
            **OPTIONS[1],
            "children": [
                {
                    **OPTIONS[1]["children"][0],
                    "children": [
                        {
                            **OPTIONS[1]["children"][0]["children"][0],
                            "code": 453400,
                        }
                    ],
                }
            ],
        },
    ]
    return dac.Cascader(
        options=options,
        defaultValue=["zhejiang", "hangzhou", "xihu"],
        displayRender={"function": "cascader.displayWithCode"},
        optionRender={"function": "cascader.optionWithValue"},
        style={"width": "100%"},
    )


def search():
    options = [
        {
            **OPTIONS[0],
            "children": [
                {
                    **OPTIONS[0]["children"][0],
                    "children": [
                        OPTIONS[0]["children"][0]["children"][0],
                        {
                            "value": "xiasha",
                            "label": "下沙",
                            "disabled": True,
                        },
                    ],
                }
            ],
        },
        OPTIONS[1],
    ]
    return dac.Cascader(
        id="cascader-search",
        options=options,
        placeholder="请选择",
        showSearch={"filter": {"function": "cascader.filter"}},
        searchValue="",
        style={"width": 240},
    )


def lazy_load():
    return dac.Flex(
        [
            dac.Cascader(
                id="cascader-lazy",
                options=[
                    {"value": "zhejiang", "label": "浙江", "isLeaf": False},
                    {"value": "jiangsu", "label": "江苏", "isLeaf": False},
                ],
                loadData=True,
                loadedOptions=[],
                changeOnSelect=True,
                style={"width": 240},
            ),
            html.Div(id="cascader-lazy-output"),
        ],
        vertical=True,
        gap="small",
    )


def custom_fields():
    options = [
        {
            "code": "zhejiang",
            "name": "浙江",
            "items": [
                {
                    "code": "hangzhou",
                    "name": "杭州",
                    "items": [{"code": "xihu", "name": "西湖"}],
                }
            ],
        },
        {
            "code": "jiangsu",
            "name": "江苏",
            "items": [
                {
                    "code": "nanjing",
                    "name": "南京",
                    "items": [{"code": "zhonghuamen", "name": "中华门"}],
                }
            ],
        },
    ]
    return dac.Cascader(
        fieldNames={"label": "name", "value": "code", "children": "items"},
        options=options,
        placeholder="请选择",
        style={"width": 240},
    )


def prefix_suffix():
    return dac.Flex(
        [
            dac.Cascader(
                suffixIcon=dac.Icon(icon="smile-outlined"),
                options=OPTIONS,
                placeholder="请选择",
            ),
            dac.Cascader(suffixIcon="ab", options=OPTIONS, placeholder="请选择"),
            dac.Cascader(
                expandIcon=dac.Icon(icon="smile-outlined"),
                options=OPTIONS,
                placeholder="请选择",
            ),
            dac.Cascader(expandIcon="ab", options=OPTIONS, placeholder="请选择"),
            dac.Cascader(
                prefix=dac.Icon(icon="smile-outlined"),
                options=OPTIONS,
                placeholder="请选择",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def custom_popup():
    return dac.Cascader(
        options=OPTIONS,
        popupRender={"function": "cascader.popupRender"},
        placeholder="请选择",
        style={"width": 240},
    )


def placement():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="cascader-placement-control",
                value="topLeft",
                optionType="button",
                options=["topLeft", "topRight", "bottomLeft", "bottomRight"],
                style={"width": "fit-content"},
            ),
            dac.Cascader(
                id="cascader-placement",
                options=OPTIONS,
                placeholder="请选择",
                placement="topLeft",
                style={"width": 240},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def variants():
    return dac.Flex(
        [
            dac.Cascader(
                placeholder="请选择",
                variant=variant,
                options=OPTIONS,
                style={"width": 240},
            )
            for variant in ("borderless", "filled", "outlined", "underlined")
        ],
        vertical=True,
        gap="medium",
    )


def status():
    return dac.Flex(
        [
            dac.Cascader(
                status="error",
                placeholder="错误",
                options=OPTIONS,
                style={"width": 240},
            ),
            dac.Cascader(
                status="warning",
                multiple=True,
                placeholder="多选警告",
                options=OPTIONS,
                style={"width": 240},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def semantic_style():
    options = [
        {
            **OPTIONS[0],
            "value": "meet-student",
            "label": "遇见学生",
        },
        OPTIONS[1],
    ]
    return dac.Flex(
        [
            dac.Cascader(
                options=options,
                placeholder="对象样式",
                classNames={"root": "rounded-lg"},
                styles={
                    "prefix": {"color": "#cccccc"},
                    "suffix": {"color": "#cccccc"},
                },
                prefix=dac.Icon(icon="home-outlined"),
            ),
            dac.Cascader(
                options=options,
                placeholder="函数样式",
                variant="filled",
                classNames={"root": "rounded-lg"},
                styles={"function": "cascader.semanticStyles"},
                prefix=dac.Icon(icon="check-outlined"),
            ),
        ],
        vertical=True,
        gap="medium",
    )


def panel():
    return dac.Flex(
        [
            dac.Switch(
                id="cascader-panel-disabled",
                checked=False,
                checkedChildren="启用",
                unCheckedChildren="禁用",
            ),
            dac.CascaderPanel(
                id="cascader-panel-single",
                options=OPTIONS,
                value=None,
                disabled=False,
            ),
            dac.CascaderPanel(
                id="cascader-panel-multiple",
                multiple=True,
                options=OPTIONS,
                value=[],
                disabled=False,
            ),
        ],
        vertical=True,
        gap="small",
        align="flex-start",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Cascader(
                id="cascader-state",
                value=None,
                options=OPTIONS,
                allowClear=True,
                showSearch=True,
                searchValue="",
                selectedOptions=[],
                placeholder="请选择",
                style={"width": 260},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            id="cascader-state-output",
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


CASCADER_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.cascader = dacfuncs.cascader || {};

dacfuncs.cascader.lastLabel = function (labels) {
    return labels[labels.length - 1];
};

dacfuncs.cascader.displayWithCode = function (labels, selectedOptions) {
    return labels.map(function (label, index) {
        var option = selectedOptions[index] || {};
        if (index === labels.length - 1) {
            return React.createElement(
                "span",
                { key: index },
                label,
                " (",
                React.createElement("a", null, option.code),
                ")"
            );
        }
        return React.createElement("span", { key: index }, label, " / ");
    });
};

dacfuncs.cascader.optionWithValue = function (option) {
    return React.createElement("span", null, option.label, " (", option.value, ")");
};

dacfuncs.cascader.filter = function (inputValue, path) {
    return path.some(function (option) {
        return String(option.label || "").toLowerCase().includes(String(inputValue || "").toLowerCase());
    });
};

dacfuncs.cascader.popupRender = function (menus) {
    return React.createElement(
        "div",
        null,
        menus,
        React.createElement("div", { style: { height: 1, margin: 0, background: "var(--ant-color-split)" } }),
        React.createElement("div", { style: { padding: 8, color: "var(--ant-color-text)" } }, "页脚内容并不短")
    );
};

dacfuncs.cascader.semanticStyles = function (info) {
    if (info && info.props && info.props.variant === "filled") {
        return {
            prefix: { color: "var(--ant-color-primary)" },
            suffix: { color: "var(--ant-color-primary)" },
            popup: { listItem: { color: "var(--ant-color-primary)" } }
        };
    }
    return {};
};"""

CUSTOM_TRIGGER_CALLBACK = """@app.callback(
    Output("cascader-custom-trigger-text", "children"),
    Input("cascader-custom-trigger", "selectedOptions"),
)
def update_custom_trigger(selected_options):
    if not selected_options:
        return "未选择"
    return ", ".join(str(option.get("label", "")) for option in selected_options)
"""

PLACEMENT_CALLBACK = """@app.callback(
    Output("cascader-placement", "placement"),
    Input("cascader-placement-control", "value"),
)
def update_cascader_placement(value):
    return value
"""

PANEL_CALLBACK = """@app.callback(
    Output("cascader-panel-single", "disabled"),
    Output("cascader-panel-multiple", "disabled"),
    Input("cascader-panel-disabled", "checked"),
)
def update_cascader_panel_disabled(disabled):
    return disabled, disabled
"""

LAZY_CALLBACK = """import time

@app.callback(
    Output("cascader-lazy", "options"),
    Output("cascader-lazy-output", "children"),
    Input("cascader-lazy", "loadedOptions"),
    State("cascader-lazy", "loadedNode"),
    State("cascader-lazy", "options"),
    prevent_initial_call=True,
)
def load_cascader_options(selected_options, loadedNode, options):
    if not selected_options:
        return no_update, no_update
    target = selected_options[-1]
    if target.get("isLeaf") or target.get("children"):
        return no_update, no_update
    time.sleep(0.5)
    target_value = target.get("value")
    updated = [dict(option) for option in options]
    for option in updated:
        if option.get("value") == target_value:
            option["children"] = [
                {"label": f"{option['label']} 动态选项 1", "value": "dynamic1"},
                {"label": f"{option['label']} 动态选项 2", "value": "dynamic2"},
            ]
    return updated, f"已加载 {target.get('label')}，累计加载 {loadedNode} 次"
"""

STATE_CALLBACK = """@app.callback(
    Output("cascader-state-output", "code"),
    Input("cascader-state", "value"),
    Input("cascader-state", "selectedOptions"),
    Input("cascader-state", "searchValue"),
    Input("cascader-state", "open"),
    Input("cascader-state", "value"),
    Input("cascader-state", "searchValue"),
    Input("cascader-state", "value"),
)
def show_cascader_state(
    value,
    selected_options,
    search_value,
    open_,
    value,
    searchValue,
    value,
):
    return (
        f"value={value!r}\\n"
        f"selectedOptions={selected_options!r}\\n"
        f"searchValue={search_value!r}, searchValue={searchValue}\\n"
        f"open={open_!r}\\n"
        f"value={value}, value={value}"
    )
"""

DEMOS = (
    DemoSpec("cascader-basic", "cascader", "基本", "省市区级联选择", basic),
    DemoSpec("cascader-default-value", "cascader", "默认值", "通过数组指定默认路径", default_value),
    DemoSpec(
        "cascader-custom-trigger",
        "cascader",
        "可以自定义显示",
        "切换按钮和选择结果分开显示",
        custom_trigger,
        python_callback=CUSTOM_TRIGGER_CALLBACK,
    ),
    DemoSpec(
        "cascader-hover",
        "cascader",
        "移入展开",
        "移入选项展开下级菜单，点击完成选择",
        hover,
        javascript=CASCADER_JS,
    ),
    DemoSpec("cascader-disabled-option", "cascader", "禁用选项", "通过 disabled 禁用指定选项", disabled_option),
    DemoSpec(
        "cascader-change-on-select",
        "cascader",
        "选择即改变",
        "允许只选择父级选项",
        change_on_select,
    ),
    DemoSpec("cascader-multiple", "cascader", "多选", "一次选择多个级联选项", multiple, wide=True),
    DemoSpec(
        "cascader-checked-strategy",
        "cascader",
        "自定义回填方式",
        "通过 showCheckedStrategy 控制多选回填方式",
        checked_strategy,
        wide=True,
    ),
    DemoSpec("cascader-size", "cascader", "大小", "展示大、中、小三种尺寸", sizes),
    DemoSpec(
        "cascader-custom-render",
        "cascader",
        "自定义已选项",
        "自定义路径回填内容和下拉选项",
        custom_render,
        javascript=CASCADER_JS,
        wide=True,
    ),
    DemoSpec(
        "cascader-search",
        "cascader",
        "搜索",
        "直接搜索并选择级联选项",
        search,
        javascript=CASCADER_JS,
    ),
    DemoSpec(
        "cascader-lazy",
        "cascader",
        "动态加载选项",
        "展开父级时通过 Dash 回调异步加载子选项",
        lazy_load,
        python_callback=LAZY_CALLBACK,
        source="dash",
    ),
    DemoSpec("cascader-fields", "cascader", "自定义字段名", "映射自定义选项字段", custom_fields),
    DemoSpec("cascader-prefix-suffix", "cascader", "前后缀", "自定义前缀、后缀和展开图标", prefix_suffix),
    DemoSpec(
        "cascader-custom-popup",
        "cascader",
        "扩展菜单",
        "通过 popupRender 扩展下拉菜单",
        custom_popup,
        javascript=CASCADER_JS,
    ),
    DemoSpec(
        "cascader-placement",
        "cascader",
        "弹出位置",
        "手动指定弹出菜单的位置",
        placement,
        python_callback=PLACEMENT_CALLBACK,
    ),
    DemoSpec("cascader-variant", "cascader", "形态变体", "展示四种输入形态", variants),
    DemoSpec("cascader-status", "cascader", "自定义状态", "设置错误或警告校验状态", status),
    DemoSpec(
        "cascader-style-class",
        "cascader",
        "自定义语义结构的样式和类",
        "通过 classNames 和 styles 定制语义结构",
        semantic_style,
        javascript=CASCADER_JS,
    ),
    DemoSpec(
        "cascader-panel",
        "cascader",
        "面板使用",
        "直接展示单选和多选级联面板",
        panel,
        python_callback=PANEL_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "cascader-dash-state",
        "cascader",
        "Dash 状态回调",
        "监听选择、搜索、清除和浮层变化",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
        wide=True,
    ),
)


def _register_lazy_callback(app):
    @app.callback(
        Output("cascader-lazy", "options"),
        Output("cascader-lazy-output", "children"),
        prevent_initial_call=True,
        inputs={
            "selected_options": Input("cascader-lazy", "loadedOptions"),
            "loadedNode": State("cascader-lazy", "loadedOptions"),
            "options": State("cascader-lazy", "options"),
        },
    )
    def load_cascader_options(selected_options, loadedNode, options):
        if not selected_options:
            return no_update, no_update
        target = selected_options[-1]
        if target.get("isLeaf") or target.get("children"):
            return no_update, no_update
        time.sleep(0.5)
        target_value = target.get("value")
        updated = [dict(option) for option in options]
        for option in updated:
            if option.get("value") == target_value:
                option["children"] = [
                    {"label": f"{option['label']} 动态选项 1", "value": "dynamic1"},
                    {"label": f"{option['label']} 动态选项 2", "value": "dynamic2"},
                ]
        return updated, f"已加载 {target.get('label')}，累计加载 {loadedNode} 次"


def register_callbacks(app):
    _register_lazy_callback(app)

    @app.callback(
        Output("cascader-custom-trigger-text", "children"),
        Input("cascader-custom-trigger", "selectedOptions"),
    )
    def update_custom_trigger(selected_options):
        if not selected_options:
            return "未选择"
        return ", ".join(str(option.get("label", "")) for option in selected_options)

    @app.callback(Output("cascader-placement", "placement"), Input("cascader-placement-control", "value"))
    def update_cascader_placement(value):
        return value

    @app.callback(
        Output("cascader-panel-single", "disabled"),
        Output("cascader-panel-multiple", "disabled"),
        Input("cascader-panel-disabled", "checked"),
    )
    def update_cascader_panel_disabled(disabled):
        return disabled, disabled

    @app.callback(
        Output("cascader-state-output", "code"),
        inputs={
            "value": Input("cascader-state", "value"),
            "selected_options": Input("cascader-state", "selectedOptions"),
            "search_value": Input("cascader-state", "searchValue"),
            "open_": Input("cascader-state", "open"),
        },
    )
    def show_cascader_state(value, selected_options, search_value, open_):
        return f"value={value!r}\nselectedOptions={selected_options!r}\nsearchValue={search_value!r}\nopen={open_!r}"
