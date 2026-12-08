from __future__ import annotations

from inspect import getsource
from textwrap import dedent
from typing import Any, Literal, TypeAlias

from dash import dcc, html

import dash_antd_components as dac
from dash_antd_components.Icon import IconName

from ....callbacks.navigation.dropdown import register_button_messages, register_selection_actions
from ....config import ASSETS_PATH
from ...spec import DemoSpec

BASE_ITEMS: list[dac.Dropdown.MenuItems] = [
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


def dropdown_trigger(text, trigger_id=None):
    kwargs: dict[str, Any] = {"id": trigger_id} if trigger_id is not None else {}
    return dac.Space([text, dac.Icon(icon="down-outlined")], className="cursor-pointer text-blue-500", **kwargs)


def basic():
    items: list[dac.Dropdown.MenuItems] = [
        BASE_ITEMS[0],
        {
            **BASE_ITEMS[1],
            "icon": dac.Icon(icon="smile-outlined"),
            "disabled": True,
        },
        {**BASE_ITEMS[2], "disabled": True},
        {"key": "4", "danger": True, "label": "危险操作"},
    ]
    return dac.Dropdown(dropdown_trigger("鼠标移入"), menu={"items": items})


def extra():
    items: list[dac.Dropdown.MenuItems] = [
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
    return dac.Dropdown(dropdown_trigger("鼠标移入"), menu={"items": items})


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
                [
                    dac.Dropdown(
                        dac.Button(value),
                        menu={"items": BASE_ITEMS},
                        placement=value,
                    )
                    for value in row
                ],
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
    return dac.Dropdown(dropdown_trigger("鼠标移入"), menu={"items": items})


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
    return dac.Dropdown(dropdown_trigger("点击打开"), menu={"items": items}, trigger=["click"])


def event():
    return dac.Flex(
        [
            dac.Dropdown(
                dropdown_trigger("鼠标移入并点击菜单项"),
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
    items: list[dac.Dropdown.MenuItems] = [
        {"key": str(index), "label": f"第 {index} 个菜单项", "icon": dac.Icon(icon="user-outlined")} for index in range(1, 5)
    ]
    items[2]["danger"] = True
    items[3].update({"danger": True, "disabled": True})

    def main_id(index):
        return {"type": "dropdown-button-main", "index": index}

    def menu_id(index):
        return {"type": "dropdown-button-menu", "index": index}

    def compact(index, label, icon: IconName = "ellipsis-outlined", **button_props):
        return dac.CompactSpace(
            [
                dac.Button(label, id=main_id(index), **button_props),
                dac.Dropdown(
                    dac.Button(icon=dac.Icon(icon=icon), **button_props),
                    id=menu_id(index),
                    menu={"items": items},
                    placement="bottomRight",
                    disabled=button_props.get("disabled", False),
                ),
            ]
        )

    return dac.Space(
        [
            compact(1, "Dropdown"),
            compact(2, "Dropdown", "user-outlined"),
            compact(3, "Dropdown", disabled=True),
            dac.CompactSpace(
                [
                    dac.Tooltip(dac.Button("With Tooltip", id=main_id(4)), title="tooltip"),
                    dac.Dropdown(dac.Button(loading=True), id=menu_id(4), menu={"items": items}, placement="bottomRight"),
                ]
            ),
            dac.Dropdown(
                dac.Button("Button", id=main_id(5), icon=dac.Icon(icon="down-outlined"), iconPlacement="end"),
                id=menu_id(5),
                menu={"items": items},
            ),
            compact(6, "Danger", danger=True),
            dcc.Store(
                id="dropdown-button-message-text",
                data={"dropdown-button-main": "点击了主按钮。", "dropdown-button-menu": "点击了菜单项。"},
            ),
            dac.Message(id="dropdown-button-message", type="info"),
        ],
        id="dropdown-button-demo",
        wrap=True,
    )


def custom_dropdown():
    return dac.Dropdown(
        dropdown_trigger("鼠标移入"),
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
    items: list[dac.Dropdown.MenuItems] = [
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
    return dac.Dropdown(dropdown_trigger("多级菜单"), menu={"items": items})


def controlled_open():
    return dac.Dropdown(
        dropdown_trigger("鼠标移入", trigger_id="dropdown-controlled-trigger"),
        id="dropdown-controlled-demo",
        menu={
            "items": [
                {"key": "1", "label": "点击后不关闭菜单"},
                {"key": "2", "label": "点击后仍不关闭菜单"},
                {"key": "3", "label": "点击后关闭菜单"},
            ],
            # Multiple selection suppresses automatic closing; this demo does not select items.
            "selectable": True,
            "multiple": True,
            "selectedKeys": [],
        },
        open=False,
        trigger=["hover"],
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
    items: list[dac.Dropdown.MenuItems] = [{"label": "提交并继续", "key": "1"}]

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
                dropdown_trigger("可选菜单", trigger_id="dropdown-selectable-trigger"),
                id="dropdown-selectable-demo",
                menu={
                    "items": [
                        {"key": "1", "label": "选项 1"},
                        {"key": "2", "label": "选项 2"},
                        {"key": "3", "label": "选项 3"},
                    ],
                    "selectable": True,
                },
                selectedKeys=["3"],
                trigger=["hover"],
            ),
            dac.Text(id="dropdown-selectable-output", type="secondary"),
        ],
        vertical=True,
        align="flex-start",
        gap=12,
    )


def selection_actions():
    aria_hidden: dict[str, Any] = {"aria-hidden": "true"}
    return html.Div(
        [
            html.Div(
                dac.Dropdown(
                    html.Span(),
                    id="dropdown-selection-menu",
                    menu={
                        "items": [
                            {"key": "mask", "label": "屏蔽关键词"},
                            {"key": "mark", "label": "标记关键词"},
                            {"key": "search", "label": "搜索关键词"},
                        ]
                    },
                    open=False,
                    trigger=[],
                    placement="bottom",
                    classNames={"root": "dropdown-selection-popup"},
                ),
                id="dropdown-selection-anchor",
                style={
                    "position": "fixed",
                    "display": "grid",
                    "width": 1,
                    "height": 1,
                    "left": -9999,
                    "top": -9999,
                    "pointerEvents": "none",
                },
                **aria_hidden,
            ),
            html.P(
                "选中本段中的文字，即可在选区旁打开菜单。试试屏蔽、标记或搜索关键词。示例：Alice，电话 13800138000，证件号 110101199001011234。",  # noqa: E501
                id="dropdown-selection-text",
                style={
                    "margin": 0,
                    "padding": "var(--ant-padding-lg)",
                    "userSelect": "text",
                    "color": "var(--ant-color-text)",
                    "backgroundColor": "var(--ant-color-bg-layout)",
                    "borderRadius": "var(--ant-border-radius-lg)",
                },
            ),
            dac.Message(id="dropdown-selection-message", type="info"),
        ]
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
                dac.Button(dropdown_trigger("对象样式")),
                menu={"items": items},
                placement="bottomLeft",
                classNames=class_names,
                styles=object_styles,
            ),
            dac.Dropdown(
                dac.Button(dropdown_trigger("Python 样式"), type="primary"),
                menu={"items": items},
                placement="bottomLeft",
                classNames=class_names,
                styles={"root": {"borderColor": "#1890ff", "borderRadius": 8}},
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
app.clientside_callback(
    '''function (clicks, activeKey) {
        return clicks && activeKey === "3" ? false : window.dash_clientside.no_update;
    }''',
    Output("dropdown-controlled-demo", "open"),
    Input("dropdown-controlled-demo", "n_clicks"),
    State("dropdown-controlled-demo", "activeKey"),
    prevent_initial_call=True,
)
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
    DemoSpec("dropdown-placement", "dropdown", "弹出位置", "支持 12 个弹出位置", placement),
    DemoSpec("dropdown-arrow", "dropdown", "箭头", "显示下拉菜单箭头", arrow),
    DemoSpec("dropdown-item", "dropdown", "其他元素", "分割线和不可用菜单项", item),
    DemoSpec(
        "dropdown-arrow-center",
        "dropdown",
        "箭头指向",
        "让箭头指向目标元素的中心",
        arrow_center,
    ),
    DemoSpec("dropdown-trigger", "dropdown", "触发方式", "将默认移入触发改为点击触发", trigger),
    DemoSpec(
        "dropdown-event",
        "dropdown",
        "触发事件",
        "通过 activeKey 和 n_clicks 响应菜单项点击",
        event,
        python_callback=EVENT_CALLBACK,
    ),
    DemoSpec(
        "dropdown-button",
        "dropdown",
        "带下拉框的按钮",
        "组合主按钮和下拉菜单，点击主按钮或菜单项时显示提示",
        dropdown_button,
        python_preamble="from dash import ALL, Input, Output, State, ctx\nfrom dash.exceptions import PreventUpdate",
        python_callback=dedent("\n".join(getsource(register_button_messages).splitlines()[1:])),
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
    ),
    DemoSpec("dropdown-context-menu", "dropdown", "右键菜单", "使用鼠标右键触发菜单", context_menu),
    DemoSpec(
        "dropdown-loading",
        "dropdown",
        "加载中状态",
        "组合加载状态按钮与下拉菜单",
        loading,
        python_callback=LOADING_CALLBACK,
    ),
    DemoSpec(
        "dropdown-selectable",
        "dropdown",
        "菜单选择",
        "启用 selectable，默认选择第三项，并通过 selectedKeys 监听选择结果",
        selectable,
        python_callback=SELECTABLE_CALLBACK,
    ),
    DemoSpec(
        "dropdown-selection-actions",
        "dropdown",
        "划词操作",
        "选中文字后，在选区旁显示操作菜单",
        selection_actions,
        javascript=(ASSETS_PATH / "js" / "dropdown-selection.js").read_text(encoding="utf-8"),
        python_preamble="from dash import ClientsideFunction, Input, Output, State",
        python_callback=dedent("\n".join(getsource(register_selection_actions).splitlines()[1:])),
    ),
    DemoSpec(
        "dropdown-style-class",
        "dropdown",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
)
