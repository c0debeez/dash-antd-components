from __future__ import annotations

from typing import Any

from dash import Input, Output, State, dcc, html

import dash_antd_components as dac
from dash_antd_components.Icon import IconName

from ..spec import DemoSpec


def _icon(name: IconName):
    return dac.Icon(icon=name)


INLINE_ITEMS = [
    {
        "key": "sub1",
        "label": "导航一",
        "icon": _icon("mail-outlined"),
        "children": [
            {
                "key": "g1",
                "label": "项目一",
                "type": "group",
                "children": [{"key": "1", "label": "选项一"}, {"key": "2", "label": "选项二"}],
            },
            {
                "key": "g2",
                "label": "项目二",
                "type": "group",
                "children": [{"key": "3", "label": "选项三"}, {"key": "4", "label": "选项四"}],
            },
        ],
    },
    {
        "key": "sub2",
        "label": "导航二",
        "icon": _icon("appstore-outlined"),
        "children": [
            {"key": "5", "label": "选项五"},
            {"key": "6", "label": "选项六"},
            {
                "key": "sub3",
                "label": "子菜单",
                "children": [{"key": "7", "label": "选项七"}, {"key": "8", "label": "选项八"}],
            },
        ],
    },
    {"type": "divider"},
    {
        "key": "sub4",
        "label": "导航三",
        "icon": _icon("setting-outlined"),
        "children": [
            {"key": "9", "label": "选项九"},
            {"key": "10", "label": "选项十"},
            {"key": "11", "label": "选项十一"},
            {"key": "12", "label": "选项十二"},
        ],
    },
    {
        "key": "grp",
        "label": "分组",
        "type": "group",
        "children": [{"key": "13", "label": "选项十三"}, {"key": "14", "label": "选项十四"}],
    },
]

COLLAPSED_ITEMS = [
    {"key": "1", "icon": _icon("pie-chart-outlined"), "label": "选项一"},
    {"key": "2", "icon": _icon("desktop-outlined"), "label": "选项二"},
    {"key": "3", "icon": _icon("container-outlined"), "label": "选项三"},
    {
        "key": "sub1",
        "label": "导航一",
        "icon": _icon("mail-outlined"),
        "children": [{"key": str(index), "label": f"选项 {index}"} for index in range(5, 9)],
    },
    {
        "key": "sub2",
        "label": "导航二",
        "icon": _icon("appstore-outlined"),
        "children": [
            {"key": "9", "label": "选项九"},
            {"key": "10", "label": "选项十"},
            {
                "key": "sub3",
                "label": "子菜单",
                "children": [{"key": "11", "label": "选项十一"}, {"key": "12", "label": "选项十二"}],
            },
        ],
    },
]

SINGLE_PARENT_SOURCES: tuple[tuple[int, IconName], ...] = (
    (1, "mail-outlined"),
    (2, "appstore-outlined"),
    (3, "setting-outlined"),
)

SINGLE_PARENT_ITEMS: list[dict[str, Any]] = [
    {
        "key": str(section),
        "icon": _icon(icon),
        "label": f"导航 {section}",
        "children": [{"key": f"{section}{index}", "label": f"选项 {index}"} for index in range(1, 5)],
    }
    for section, icon in SINGLE_PARENT_SOURCES
]
SINGLE_PARENT_ITEMS[1]["children"][2] = {
    "key": "23",
    "label": "子菜单",
    "children": [{"key": f"23{index}", "label": f"选项 {index}"} for index in range(1, 4)],
}

THEME_ITEMS = [item for item in INLINE_ITEMS if item and item.get("type") not in {"divider", "group"}]

SWITCH_ITEMS = [
    {"key": "1", "icon": _icon("mail-outlined"), "label": "导航一"},
    {"key": "2", "icon": _icon("calendar-outlined"), "label": "导航二"},
    *THEME_ITEMS[1:],
    {
        "key": "link",
        "icon": _icon("link-outlined"),
        "label": "Ant Design",
        "href": "https://ant.design",
        "target": "_blank",
    },
]

SUBMENU_THEME_ITEMS = [
    {
        "key": "sub1",
        "icon": _icon("mail-outlined"),
        "label": "导航一",
        "theme": "light",
        "children": [{"key": str(index), "label": f"选项 {index}"} for index in range(1, 4)],
    },
    {"key": "5", "label": "选项五"},
    {"key": "6", "label": "选项六"},
]

STYLE_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.menu = dacfuncs.menu || {};

dacfuncs.menu.semanticStyles = function (info) {
    var items = info && info.props && info.props.items || [];
    return {
        root: {
            backgroundColor: items.length > 1 ? "rgba(240, 249, 255, 0.6)" : "rgba(255, 255, 255)"
        }
    };
};

dacfuncs.menu.popupRender = function (node, info) {
    var item = info && info.item || {};
    var children = (item.children || []).map(function (child) {
        return React.createElement("div", { key: child.key, style: { minWidth: 0 } }, child);
    });
    return React.createElement(
        "div",
        {
        "data-menu-navigation-popup": true,
        "className": (
                "bg-white text-black/[0.88] " +
                "dark:bg-[#1f1f1f] dark:text-white/[0.88]"
            ),
            style: {
                display: "flex",
                flexDirection: "column",
                gap: 16,
                minWidth: 480,
                padding: 16,
                borderRadius: 8,
                boxShadow: "0 6px 16px 0 rgba(0, 0, 0, 0.08)"
            }
        },
        React.createElement(
            "h3",
            {
                "className": (
                    "border-b border-solid border-black/[0.06] text-inherit " +
                    "dark:border-white/[0.12]"
                ),
                style: {
                    margin: 0,
                    paddingBottom: 8,
                    fontSize: 24,
                    fontWeight: 600,
                    lineHeight: 1.333
                }
            },
            item.title || item.label || "Menu"
        ),
        React.createElement(
            "div",
            {
                "data-menu-navigation-grid": true,
                style: {
                    display: "grid",
                    gridTemplateColumns: "repeat(2, minmax(0, 1fr))",
                    columnGap: 16
                }
            },
            children
        )
    );
};"""


def horizontal():
    items = [
        {"label": "导航一", "key": "mail", "icon": _icon("mail-outlined")},
        {"label": "导航二", "key": "app", "icon": _icon("appstore-outlined"), "disabled": True},
        {
            "label": "导航三 - 子菜单",
            "key": "SubMenu",
            "icon": _icon("setting-outlined"),
            "children": [
                {
                    "type": "group",
                    "label": "项目一",
                    "children": [{"label": "选项一", "key": "setting:1"}, {"label": "选项二", "key": "setting:2"}],
                },
                {
                    "type": "group",
                    "label": "项目二",
                    "children": [{"label": "选项三", "key": "setting:3"}, {"label": "选项四", "key": "setting:4"}],
                },
            ],
        },
        {"key": "ant-design", "label": "导航四 - 链接", "href": "https://ant.design", "target": "_blank"},
    ]
    return dac.Menu(mode="horizontal", selectedKeys=["mail"], items=items, className="min-w-0 flex-auto")


def inline():
    return dac.Menu(
        style={"width": 256},
        defaultSelectedKeys=["1"],
        defaultOpenKeys=["sub1"],
        mode="inline",
        items=INLINE_ITEMS,
    )


def inline_collapsed():
    return html.Div(
        [
            dac.Button(
                id="menu-collapse-button",
                type="primary",
                icon=_icon("menu-fold-outlined"),
                className="mb-4",
            ),
            dac.Menu(
                id="menu-collapse-demo",
                defaultSelectedKeys=["1"],
                defaultOpenKeys=["sub1"],
                mode="inline",
                theme="dark",
                inlineCollapsed=False,
                items=COLLAPSED_ITEMS,
            ),
        ],
        style={"width": 256},
    )


def tooltip():
    return html.Div(
        [
            dac.Space(
                [
                    dac.Button(
                        id="menu-tooltip-collapse-button",
                        type="primary",
                        icon=_icon("menu-fold-outlined"),
                    ),
                    dac.Switch(
                        id="menu-tooltip-switch",
                        checked=True,
                        checkedChildren="提示开启",
                        unCheckedChildren="提示关闭",
                    ),
                ],
                className="mb-4",
            ),
            dac.Menu(
                id="menu-tooltip-demo",
                defaultSelectedKeys=["1"],
                defaultOpenKeys=["sub1"],
                mode="inline",
                theme="dark",
                inlineCollapsed=False,
                tooltip={"placement": "left"},
                items=COLLAPSED_ITEMS,
            ),
        ],
        style={"width": 256},
    )


def single_parent():
    return html.Div(
        [
            dcc.Store(id="menu-single-parent-previous", data=["2", "23"]),
            dac.Menu(
                id="menu-single-parent-demo",
                mode="inline",
                defaultSelectedKeys=["231"],
                openKeys=["2", "23"],
                style={"width": 256},
                items=SINGLE_PARENT_ITEMS,
            ),
        ]
    )


def vertical():
    return dac.Menu(style={"width": 256}, mode="vertical", items=INLINE_ITEMS[:2] + [INLINE_ITEMS[3]])


def theme():
    return dac.Space(
        [
            dac.Switch(
                id="menu-theme-switch",
                checked=True,
                checkedChildren="深色",
                unCheckedChildren="浅色",
            ),
            dac.Menu(
                id="menu-theme-demo",
                theme="dark",
                style={"width": 256},
                defaultOpenKeys=["sub1"],
                selectedKeys=["1"],
                mode="inline",
                items=THEME_ITEMS,
            ),
        ],
        vertical=True,
        size=16,
    )


def submenu_theme():
    return html.Div(
        dac.Space(
            [
                dac.Switch(
                    id="menu-submenu-theme-switch",
                    checked=False,
                    checkedChildren="深色",
                    unCheckedChildren="浅色",
                ),
                dac.Menu(
                    id="menu-submenu-theme-demo",
                    style={"width": 256},
                    openKeys=["sub1"],
                    selectedKeys=["1"],
                    mode="vertical",
                    theme="dark",
                    items=SUBMENU_THEME_ITEMS,
                    popupContainer="#menu-submenu-theme-container",
                ),
            ],
            vertical=True,
            size=16,
        ),
        id="menu-submenu-theme-container",
    )


def switch_mode():
    return dac.Space(
        [
            dac.Space(
                [
                    dac.Switch(id="menu-mode-switch", checked=False),
                    dac.Text("切换菜单类型"),
                    dac.Divider(vertical=True),
                    dac.Switch(id="menu-style-switch", checked=False),
                    dac.Text("切换主题"),
                ],
                wrap=True,
            ),
            dac.Menu(
                id="menu-switch-demo",
                style={"width": 256},
                defaultSelectedKeys=["1"],
                defaultOpenKeys=["sub1"],
                mode="inline",
                theme="light",
                items=SWITCH_ITEMS,
            ),
        ],
        vertical=True,
        size=16,
    )


def semantic_style():
    items = [
        {
            "key": "SubMenu",
            "label": "导航一",
            "children": [
                {
                    "key": "g1",
                    "label": "项目一",
                    "type": "group",
                    "children": [{"key": "1", "label": "选项一"}, {"key": "2", "label": "选项二"}],
                }
            ],
        },
        {"key": "mail", "label": "导航二"},
    ]
    class_names = {
        "root": "max-w-[600px] rounded border border-solid border-[#f0f0f0] p-2",
        "item": "text-[#1677ff]",
    }
    styles = {
        "root": {"border": "1px solid #f0f0f0", "padding": 8, "borderRadius": 4},
        "item": {"color": "#1677ff"},
        "subMenu": {"list": {"color": "#fa541c"}},
    }
    return dac.Flex(
        [
            dac.Menu(items=items, classNames=class_names, styles=styles),
            dac.Menu(
                mode="inline",
                items=items,
                classNames=class_names,
                styles={"function": "menu.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def custom_popup():
    def menu_item(title, description):
        return html.Div(
            dac.Space(
                [
                    dac.Title(title, level=5, style={"margin": 0}),
                    dac.Paragraph(description, type="secondary", style={"margin": 0}),
                ],
                vertical=True,
                size=4,
                className="p-3",
            ),
            className=("cursor-pointer rounded-md transition-all duration-300 hover:bg-black/[0.02] dark:hover:bg-white/[0.04]"),
        )

    menu_items = [
        {"key": "home", "label": "首页"},
        {
            "key": "features",
            "label": "功能",
            "children": [
                {
                    "key": "getting-started",
                    "label": menu_item("快速开始", "快速了解基础用法"),
                },
                {
                    "key": "components",
                    "label": menu_item("组件", "浏览组件库"),
                },
                {
                    "key": "templates",
                    "label": menu_item("模板", "可直接使用的模板设计"),
                },
            ],
        },
        {
            "key": "resources",
            "label": "资源",
            "children": [
                {"key": "blog", "label": menu_item("博客", "查看最新文章")},
                {"key": "community", "label": menu_item("社区", "加入开发者社区")},
            ],
        },
    ]
    return dac.ConfigProvider(
        dac.Menu(
            mode="horizontal",
            items=menu_items,
            popupRender={"function": "menu.popupRender"},
            forceSubMenuRender=True,
        ),
        theme={
            "components": {
                "Menu": {
                    "popupBg": "transparent",
                    "horizontalItemSelectedColor": "#1677ff",
                    "horizontalItemHoverColor": "#1677ff",
                },
                "Typography": {
                    "titleMarginBottom": 0,
                    "titleMarginTop": 0,
                },
            }
        },
    )


def dash_state():
    return dac.Flex(
        [
            dac.Menu(
                id="menu-state-demo",
                mode="inline",
                multiple=True,
                persistence=True,
                persisted_props=["selectedKeys", "openKeys"],
                persistence_type="local",
                openKeys=["sub1"],
                selectedKeys=["1"],
                items=INLINE_ITEMS[:2],
                style={"width": 256},
            ),
            dac.Text(id="menu-state-output", type="secondary"),
        ],
        vertical=True,
        gap=12,
    )


COLLAPSE_CALLBACK = """
@app.callback(
    Output("menu-collapse-demo", "inlineCollapsed"),
    Output("menu-collapse-button", "icon"),
    Input("menu-collapse-button", "n_clicks"),
)
def toggle_menu_collapsed(clicks):
    collapsed = bool((clicks or 0) % 2)
    icon = "menu-unfold-outlined" if collapsed else "menu-fold-outlined"
    return collapsed, dac.Icon(icon=icon)
"""

TOOLTIP_CALLBACK = """
@app.callback(
    Output("menu-tooltip-demo", "inlineCollapsed"),
    Output("menu-tooltip-demo", "tooltip"),
    Output("menu-tooltip-collapse-button", "icon"),
    Input("menu-tooltip-collapse-button", "n_clicks"),
    Input("menu-tooltip-switch", "checked"),
)
def configure_menu_tooltip(clicks, tooltip_enabled):
    collapsed = bool((clicks or 0) % 2)
    icon = "menu-unfold-outlined" if collapsed else "menu-fold-outlined"
    tooltip = {"placement": "left"} if tooltip_enabled else False
    return collapsed, tooltip, dac.Icon(icon=icon)
"""

SINGLE_PARENT_CALLBACK = """
@app.callback(
    Output("menu-single-parent-demo", "openKeys"),
    Output("menu-single-parent-previous", "data"),
    Input("menu-single-parent-demo", "openKeys"),
    State("menu-single-parent-previous", "data"),
)
def keep_one_parent_open(open_keys, previous):
    open_keys = open_keys or []
    previous = previous or []
    current = next((key for key in open_keys if key not in previous), None)
    if current is None:
        return open_keys, open_keys
    levels = {"1": 1, "2": 1, "3": 1, "23": 2}
    current_level = levels.get(current, 1)
    filtered = [
        key for key in open_keys
        if key == current or levels.get(key, 1) < current_level
    ]
    return filtered, filtered
"""

THEME_CALLBACK = """
@app.callback(Output("menu-theme-demo", "theme"), Input("menu-theme-switch", "checked"))
def change_menu_theme(checked):
    return "dark" if checked else "light"
"""

SUBMENU_THEME_CALLBACK = """
@app.callback(Output("menu-submenu-theme-demo", "items"), Input("menu-submenu-theme-switch", "checked"))
def change_submenu_theme(checked):
    items = [dict(item) for item in SUBMENU_THEME_ITEMS]
    items[0] = {**items[0], "theme": "dark" if checked else "light"}
    return items
"""

SWITCH_CALLBACK = """
@app.callback(
    Output("menu-switch-demo", "mode"),
    Output("menu-switch-demo", "theme"),
    Input("menu-mode-switch", "checked"),
    Input("menu-style-switch", "checked"),
)
def change_menu_mode(mode_checked, theme_checked):
    return ("vertical" if mode_checked else "inline"), ("dark" if theme_checked else "light")
"""

STATE_CALLBACK = """
@app.callback(
    Output("menu-state-output", "children"),
    Input("menu-state-demo", "activeKey"),
    Input("menu-state-demo", "selectedKeys"),
    Input("menu-state-demo", "openKeys"),
)
def show_menu_state(active_key, selected_keys, open_keys):
    return f"点击：{active_key or '-'}；选择：{selected_keys or []}；展开：{open_keys or []}"
"""

DEMOS = (
    DemoSpec("menu-horizontal", "menu", "顶部导航", "水平的顶部导航菜单", horizontal, wide=True),
    DemoSpec("menu-inline", "menu", "内嵌菜单", "垂直内嵌的多级菜单", inline),
    DemoSpec(
        "menu-inline-collapsed",
        "menu",
        "缩起内嵌菜单",
        "使用 inlineCollapsed 收起菜单",
        inline_collapsed,
        python_callback=COLLAPSE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "menu-tooltip",
        "menu",
        "菜单项提示",
        "配置内嵌菜单收起时的 Tooltip",
        tooltip,
        python_callback=TOOLTIP_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "menu-single-parent",
        "menu",
        "只展开当前父级菜单",
        "通过 openKeys 保持同一级只展开一个子菜单",
        single_parent,
        python_callback=SINGLE_PARENT_CALLBACK,
        source="dash",
    ),
    DemoSpec("menu-vertical", "menu", "垂直菜单", "子菜单以弹出层显示", vertical),
    DemoSpec(
        "menu-theme",
        "menu",
        "主题",
        "切换菜单的浅色与深色主题",
        theme,
        python_callback=THEME_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "menu-submenu-theme",
        "menu",
        "子菜单主题",
        "单独设置弹出子菜单的主题",
        submenu_theme,
        python_callback=SUBMENU_THEME_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "menu-switch-mode",
        "menu",
        "切换菜单类型",
        "动态切换菜单模式和主题",
        switch_mode,
        python_callback=SWITCH_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "menu-style-class",
        "menu",
        "自定义语义结构的样式和类",
        "classNames 支持对象，styles 支持对象或命名函数引用",
        semantic_style,
        javascript=STYLE_JS,
    ),
    DemoSpec(
        "menu-custom-popup",
        "menu",
        "自定义弹出框",
        "使用 popupRender 自定义子菜单弹出内容",
        custom_popup,
        javascript=STYLE_JS,
    ),
    DemoSpec(
        "menu-dash-state",
        "menu",
        "Dash 状态监听",
        "监听点击、选择和子菜单展开状态",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("menu-collapse-demo", "inlineCollapsed"),
        Output("menu-collapse-button", "icon"),
        Input("menu-collapse-button", "n_clicks"),
    )
    def toggle_menu_collapsed(clicks):
        collapsed = bool((clicks or 0) % 2)
        icon = "menu-unfold" if collapsed else "menu-fold"
        return collapsed, dac.Icon(icon=(icon) + "-outlined")

    @app.callback(
        Output("menu-tooltip-demo", "inlineCollapsed"),
        Output("menu-tooltip-demo", "tooltip"),
        Output("menu-tooltip-collapse-button", "icon"),
        Input("menu-tooltip-collapse-button", "n_clicks"),
        Input("menu-tooltip-switch", "checked"),
    )
    def configure_menu_tooltip(clicks, tooltip_enabled):
        collapsed = bool((clicks or 0) % 2)
        icon = "menu-unfold" if collapsed else "menu-fold"
        tooltip_config = {"placement": "left"} if tooltip_enabled else False
        return collapsed, tooltip_config, dac.Icon(icon=(icon) + "-outlined")

    @app.callback(
        Output("menu-single-parent-demo", "openKeys"),
        Output("menu-single-parent-previous", "data"),
        Input("menu-single-parent-demo", "openKeys"),
        State("menu-single-parent-previous", "data"),
    )
    def keep_one_parent_open(open_keys, previous):
        open_keys = open_keys or []
        previous = previous or []
        current = next((key for key in open_keys if key not in previous), None)
        if current is None:
            return open_keys, open_keys
        levels = {"1": 1, "2": 1, "3": 1, "23": 2}
        current_level = levels.get(current, 1)
        filtered = [key for key in open_keys if key == current or levels.get(key, 1) < current_level]
        return filtered, filtered

    app.callback(
        Output("menu-theme-demo", "theme"),
        Input("menu-theme-switch", "checked"),
    )(lambda checked: "dark" if checked else "light")

    @app.callback(Output("menu-submenu-theme-demo", "items"), Input("menu-submenu-theme-switch", "checked"))
    def change_submenu_theme(checked):
        items = [dict(item) for item in SUBMENU_THEME_ITEMS]
        items[0] = {**items[0], "theme": "dark" if checked else "light"}
        return items

    @app.callback(
        Output("menu-switch-demo", "mode"),
        Output("menu-switch-demo", "theme"),
        Input("menu-mode-switch", "checked"),
        Input("menu-style-switch", "checked"),
    )
    def change_menu_mode(mode_checked, theme_checked):
        return ("vertical" if mode_checked else "inline"), ("dark" if theme_checked else "light")

    @app.callback(
        Output("menu-state-output", "children"),
        inputs={
            "active_key": Input("menu-state-demo", "activeKey"),
            "selected_keys": Input("menu-state-demo", "selectedKeys"),
            "open_keys": Input("menu-state-demo", "openKeys"),
        },
    )
    def show_menu_state(active_key, selected_keys, open_keys):
        return f"点击：{active_key or '-'}；选择：{selected_keys or []}；展开：{open_keys or []}"
