from __future__ import annotations

import time
from typing import Any, Literal, TypeAlias

from dash import Input, Output, html

import dash_antd_components as dac
from dash_antd_components.Icon import IconName

from ..spec import DemoSpec

BASE_ITEMS = [
    {
        "key": "1",
        "label": html.A("第一个菜单项", href="https://www.antgroup.com", target="_blank"),
    },
    {
        "key": "2",
        "label": html.A("第二个菜单项", href="https://www.aliyun.com", target="_blank"),
    },
    {
        "key": "3",
        "label": html.A("第三个菜单项", href="https://www.luohanacademy.com", target="_blank"),
    },
]

DropdownPlacement: TypeAlias = Literal[
    "topLeft",
    "topRight",
    "bottomLeft",
    "bottomRight",
    "top",
    "bottom",
    "left",
    "leftTop",
    "leftBottom",
    "right",
    "rightTop",
    "rightBottom",
]

STYLE_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dropdown = dacfuncs.dropdown || {};

dacfuncs.dropdown.semanticStyles = function (info) {
    var trigger = info && info.props && info.props.trigger || [];
    if (trigger.includes("click")) {
        return {
            root: {
                borderColor: "#1890ff",
                borderRadius: 8
            }
        };
    }
    return {};
};"""


def _trigger(text):
    return dac.Space([text, dac.Icon(icon="down-outlined")], className="cursor-pointer text-blue-500")


def basic():
    items = [
        BASE_ITEMS[0],
        {
            **BASE_ITEMS[1],
            "icon": dac.Icon(icon="smile-outlined"),
            "disabled": True,
        },
        {**BASE_ITEMS[2], "disabled": True},
        {"key": "4", "danger": True, "label": "危险操作"},
    ]
    return dac.Dropdown(_trigger("鼠标移入"), menu={"items": items})


def extra():
    items = [
        {"key": "1", "label": "我的账户", "disabled": True},
        {"type": "divider"},
        {"key": "2", "label": "个人资料", "extra": "⌘P"},
        {"key": "3", "label": "账单", "extra": "⌘B"},
        {
            "key": "4",
            "label": "设置",
            "icon": dac.Icon(icon="setting-outlined"),
            "extra": "⌘S",
        },
    ]
    return dac.Dropdown(_trigger("鼠标移入"), menu={"items": items})


def placement():
    placements: tuple[tuple[DropdownPlacement, ...], ...] = (
        ("bottomLeft", "bottom", "bottomRight"),
        ("topLeft", "top", "topRight"),
        ("leftTop", "left", "leftBottom"),
        ("rightTop", "right", "rightBottom"),
    )
    return dac.Space(
        [
            dac.Space(
                [dac.Dropdown(dac.Button(value), menu={"items": BASE_ITEMS}, placement=value) for value in row],
                wrap=True,
            )
            for row in placements
        ],
        vertical=True,
    )


def arrow():
    placements: tuple[tuple[DropdownPlacement, ...], ...] = (
        ("bottomLeft", "bottom", "bottomRight"),
        ("topLeft", "top", "topRight"),
    )
    return dac.Space(
        [
            dac.Space(
                [dac.Dropdown(dac.Button(value), menu={"items": BASE_ITEMS}, placement=value, arrow=True) for value in row],
                wrap=True,
            )
            for row in placements
        ],
        vertical=True,
    )


def item():
    items = [
        BASE_ITEMS[0],
        BASE_ITEMS[1],
        {"type": "divider"},
        {"key": "3", "label": "第三个菜单项（禁用）", "disabled": True},
    ]
    return dac.Dropdown(_trigger("鼠标移入"), menu={"items": items})


def arrow_center():
    placements: tuple[tuple[DropdownPlacement, ...], ...] = (
        ("bottomLeft", "bottom", "bottomRight"),
        ("topLeft", "top", "topRight"),
    )
    return dac.Space(
        [
            dac.Space(
                [
                    dac.Dropdown(
                        dac.Button(value),
                        menu={"items": BASE_ITEMS},
                        placement=value,
                        arrow={"pointAtCenter": True},
                    )
                    for value in row
                ],
                wrap=True,
            )
            for row in placements
        ],
        vertical=True,
    )


def trigger():
    items = [BASE_ITEMS[0], BASE_ITEMS[1], {"type": "divider"}, {"key": "3", "label": "第三个菜单项"}]
    return dac.Dropdown(_trigger("点击打开"), menu={"items": items}, trigger=["click"])


def event():
    return dac.Flex(
        [
            dac.Dropdown(
                _trigger("鼠标移入并点击菜单项"),
                id="dropdown-event-demo",
                menu={
                    "items": [
                        {"key": "1", "label": "第一个菜单项"},
                        {"key": "2", "label": "第二个菜单项"},
                        {"key": "3", "label": "第三个菜单项"},
                    ]
                },
            ),
            dac.Text("尚未点击", id="dropdown-event-output", type="secondary"),
        ],
        vertical=True,
        align="flex-start",
        gap=12,
    )


def dropdown_button():
    items: list[dict[str, Any]] = [
        {"key": str(index), "label": f"第 {index} 个菜单项", "icon": dac.Icon(icon="user-outlined")} for index in range(1, 5)
    ]
    items[2]["danger"] = True
    items[3].update({"danger": True, "disabled": True})

    def compact(label, icon: IconName = "ellipsis-outlined", **button_props):
        return dac.CompactSpace(
            [
                dac.Button(label, **button_props),
                dac.Dropdown(
                    dac.Button(icon=dac.Icon(icon=icon), **button_props),
                    menu={"items": items},
                    placement="bottomRight",
                ),
            ]
        )

    return dac.Space(
        [
            compact("Dropdown"),
            compact("Dropdown", "user-outlined"),
            compact("Dropdown", disabled=True),
            dac.CompactSpace(
                [
                    dac.Tooltip(dac.Button("With Tooltip"), title="tooltip"),
                    dac.Dropdown(dac.Button(loading=True), menu={"items": items}, placement="bottomRight"),
                ]
            ),
            dac.Dropdown(
                dac.Button("Button", icon=dac.Icon(icon="down-outlined"), iconPlacement="end"),
                menu={"items": items},
            ),
            compact("Danger", danger=True),
        ],
        wrap=True,
    )


def custom_dropdown():
    return dac.Dropdown(
        _trigger("鼠标移入"),
        menu={"items": BASE_ITEMS},
        popupRender={
            "children": [
                dac.Divider(style={"margin": 0}),
                dac.Space(dac.Button("点击我", type="primary"), style={"padding": 8}),
            ],
            "styles": {
                "content": {
                    "backgroundColor": "var(--ant-color-bg-elevated)",
                    "borderRadius": "var(--ant-border-radius-lg)",
                    "boxShadow": "var(--ant-box-shadow-secondary)",
                },
                "menu": {"boxShadow": "none"},
            },
        },
    )


def sub_menu():
    items = [
        {
            "key": "1",
            "type": "group",
            "label": "分组标题",
            "children": [
                {"key": "1-1", "label": "第一个菜单项"},
                {"key": "1-2", "label": "第二个菜单项"},
            ],
        },
        {
            "key": "2",
            "label": "子菜单",
            "children": [
                {"key": "2-1", "label": "第三个菜单项"},
                {"key": "2-2", "label": "第四个菜单项"},
            ],
        },
        {
            "key": "3",
            "label": "禁用的子菜单",
            "disabled": True,
            "children": [
                {"key": "3-1", "label": "第五个菜单项"},
                {"key": "3-2", "label": "第六个菜单项"},
            ],
        },
    ]
    return dac.Dropdown(_trigger("多级菜单"), menu={"items": items})


def controlled_open():
    return dac.Dropdown(
        _trigger("鼠标移入"),
        id="dropdown-controlled-demo",
        menu={
            "items": [
                {"key": "1", "label": "点击后不关闭菜单"},
                {"key": "2", "label": "点击后仍不关闭菜单"},
                {"key": "3", "label": "点击后关闭菜单"},
            ]
        },
        open=False,
        trigger=["click"],
    )


def context_menu():
    return html.Div(
        dac.Dropdown(
            html.Div(
                "在此处点击鼠标右键",
                id="dropdown-context-target",
                className=(
                    "h-[200px] w-full bg-[#f5f5f5] text-center leading-[200px] "
                    "[color:rgba(0,0,0,0.45)] dark:bg-black dark:[color:rgba(255,255,255,0.45)]"
                ),
            ),
            menu={
                "items": [
                    {"key": "1", "label": "第一个菜单项"},
                    {"key": "2", "label": "第二个菜单项"},
                    {"key": "3", "label": "第三个菜单项"},
                ]
            },
            trigger=["contextMenu"],
        ),
        className="w-full [&_[data-dac-ref-target]]:!block [&_[data-dac-ref-target]]:!w-full",
    )


def loading():
    items = [{"label": "提交并继续", "key": "1"}]

    def compact(button, icon):
        return dac.CompactSpace([button, dac.Dropdown(dac.Button(icon=icon), menu={"items": items})])

    return dac.Space(
        [
            compact(dac.Button("提交", type="primary", loading=True), dac.Icon(icon="ellipsis-outlined")),
            compact(dac.Button("提交", type="primary", loading=True), dac.Icon(icon="ellipsis-outlined")),
            compact(
                dac.Button("提交", id="dropdown-loading-primary", type="primary"),
                dac.Icon(icon="ellipsis-outlined"),
            ),
            compact(dac.Button("提交", id="dropdown-loading-default"), dac.Icon(icon="down-outlined")),
            html.Div(id="dropdown-loading-primary-status", className="hidden"),
            html.Div(id="dropdown-loading-default-status", className="hidden"),
        ],
        vertical=True,
    )


def selectable():
    return dac.Flex(
        [
            dac.Dropdown(
                _trigger("可选菜单"),
                id="dropdown-selectable-demo",
                menu={
                    "items": [
                        {"key": "1", "label": "选项 1"},
                        {"key": "2", "label": "选项 2"},
                        {"key": "3", "label": "选项 3"},
                    ],
                    "selectable": True,
                },
                trigger=["click"],
            ),
            dac.Text(id="dropdown-selectable-output", type="secondary"),
        ],
        vertical=True,
        align="flex-start",
        gap=12,
    )


def semantic_style():
    items = [
        {"key": "1", "label": "个人资料"},
        {"key": "2", "label": "设置", "icon": dac.Icon(icon="setting-outlined")},
        {"type": "divider"},
        {"key": "3", "label": "退出登录", "icon": dac.Icon(icon="logout-outlined"), "danger": True},
    ]
    class_names = {"root": "border border-solid border-gray-300 bg-white dark:border-gray-600 dark:bg-gray-900"}
    object_styles = {
        "root": {"borderRadius": 4},
        "item": {"padding": "8px 12px", "fontSize": 14},
        "itemTitle": {"fontWeight": 500},
        "itemIcon": {"color": "#1890ff", "marginInlineEnd": 8},
        "itemContent": {"backgroundColor": "transparent"},
    }
    return dac.Flex(
        [
            dac.Dropdown(
                dac.Button(_trigger("对象样式")),
                menu={"items": items},
                placement="bottomLeft",
                classNames=class_names,
                styles=object_styles,
            ),
            dac.Dropdown(
                dac.Button(_trigger("函数样式"), type="primary"),
                menu={"items": items},
                placement="bottomLeft",
                classNames=class_names,
                styles={"function": "dropdown.semanticStyles"},
                trigger=["click"],
            ),
        ],
        gap="medium",
        wrap="wrap",
    )


EVENT_CALLBACK = """
@app.callback(
    Output("dropdown-event-output", "children"),
    Input("dropdown-event-demo", "activeKey"),
    Input("dropdown-event-demo", "n_clicks"),
)
def show_dropdown_click(active_key, count):
    if not active_key:
        return "尚未点击"
    return f"点击菜单项 {active_key}，累计 {count} 次"
"""

CONTROLLED_CALLBACK = """
@app.callback(
    Output("dropdown-controlled-demo", "open"),
    Input("dropdown-controlled-demo", "open"),
    Input("dropdown-controlled-demo", "activeKey"),
    Input("dropdown-controlled-demo", "openChangeSource"),
)
def control_dropdown_open(open_, active_key, source):
    if source == "menu":
        return active_key != "3"
    return open_
"""

LOADING_CALLBACK = """
import time

@app.callback(
    Output("dropdown-loading-primary-status", "children"),
    Input("dropdown-loading-primary", "n_clicks"),
    prevent_initial_call=True,
    running=[(Output("dropdown-loading-primary", "loading"), True, False)],
)
def load_primary(clicks):
    time.sleep(1.5)
    return clicks

@app.callback(
    Output("dropdown-loading-default-status", "children"),
    Input("dropdown-loading-default", "n_clicks"),
    prevent_initial_call=True,
    running=[(Output("dropdown-loading-default", "loading"), True, False)],
)
def load_default(clicks):
    time.sleep(1.5)
    return clicks
"""

SELECTABLE_CALLBACK = """
@app.callback(
    Output("dropdown-selectable-output", "children"),
    Input("dropdown-selectable-demo", "selectedKeys"),
)
def show_dropdown_selection(selected_keys):
    if not selected_keys:
        return "当前未选择"
    return f"当前选择：{', '.join(selected_keys)}"
"""


DEMOS = (
    DemoSpec("dropdown-basic", "dropdown", "基本", "最简单的下拉菜单", basic),
    DemoSpec("dropdown-extra", "dropdown", "额外节点", "带有快捷方式的下拉菜单", extra),
    DemoSpec("dropdown-placement", "dropdown", "弹出位置", "支持 12 个弹出位置", placement, wide=True),
    DemoSpec("dropdown-arrow", "dropdown", "箭头", "显示下拉菜单箭头", arrow, wide=True),
    DemoSpec("dropdown-item", "dropdown", "其他元素", "分割线和不可用菜单项", item),
    DemoSpec(
        "dropdown-arrow-center",
        "dropdown",
        "箭头指向",
        "让箭头指向目标元素的中心",
        arrow_center,
        wide=True,
    ),
    DemoSpec("dropdown-trigger", "dropdown", "触发方式", "将默认移入触发改为点击触发", trigger),
    DemoSpec(
        "dropdown-event",
        "dropdown",
        "触发事件",
        "通过 activeKey 和 n_clicks 响应菜单项点击",
        event,
        python_callback=EVENT_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "dropdown-button",
        "dropdown",
        "带下拉框的按钮",
        "组合按钮和相关功能菜单",
        dropdown_button,
        wide=True,
    ),
    DemoSpec("dropdown-custom", "dropdown", "扩展菜单", "使用 popupRender 扩展菜单内容", custom_dropdown),
    DemoSpec("dropdown-sub-menu", "dropdown", "多级菜单", "菜单支持多个层级", sub_menu),
    DemoSpec(
        "dropdown-controlled",
        "dropdown",
        "菜单隐藏方式",
        "通过 open 控制点击菜单项后的隐藏行为",
        controlled_open,
        python_callback=CONTROLLED_CALLBACK,
        source="dash",
    ),
    DemoSpec("dropdown-context-menu", "dropdown", "右键菜单", "使用鼠标右键触发菜单", context_menu),
    DemoSpec(
        "dropdown-loading",
        "dropdown",
        "加载中状态",
        "组合加载状态按钮与下拉菜单",
        loading,
        python_callback=LOADING_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "dropdown-selectable",
        "dropdown",
        "菜单选择",
        "在 menu 中启用 selectable，并通过 selectedKeys 监听选择结果",
        selectable,
        python_callback=SELECTABLE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "dropdown-style-class",
        "dropdown",
        "自定义语义结构的样式和类",
        "classNames 支持对象，styles 支持对象或命名函数引用",
        semantic_style,
        javascript=STYLE_JS,
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("dropdown-event-output", "children"),
        Input("dropdown-event-demo", "activeKey"),
        Input("dropdown-event-demo", "n_clicks"),
    )
    def show_dropdown_click(active_key, count):
        if not active_key:
            return "尚未点击"
        return f"点击菜单项 {active_key}，累计 {count} 次"

    @app.callback(
        Output("dropdown-controlled-demo", "open"),
        inputs={
            "open_": Input("dropdown-controlled-demo", "open"),
            "active_key": Input("dropdown-controlled-demo", "activeKey"),
            "source": Input("dropdown-controlled-demo", "openChangeSource"),
        },
    )
    def control_dropdown_open(open_, active_key, source):
        if source == "menu":
            return active_key != "3"
        return open_

    @app.callback(
        Output("dropdown-loading-primary-status", "children"),
        Input("dropdown-loading-primary", "n_clicks"),
        prevent_initial_call=True,
        running=[(Output("dropdown-loading-primary", "loading"), True, False)],
    )
    def load_primary(clicks):
        time.sleep(1.5)
        return clicks

    @app.callback(
        Output("dropdown-loading-default-status", "children"),
        Input("dropdown-loading-default", "n_clicks"),
        prevent_initial_call=True,
        running=[(Output("dropdown-loading-default", "loading"), True, False)],
    )
    def load_default(clicks):
        time.sleep(1.5)
        return clicks

    @app.callback(
        Output("dropdown-selectable-output", "children"),
        Input("dropdown-selectable-demo", "selectedKeys"),
    )
    def show_dropdown_selection(selected_keys):
        if not selected_keys:
            return "当前未选择"
        return f"当前选择：{', '.join(selected_keys)}"
