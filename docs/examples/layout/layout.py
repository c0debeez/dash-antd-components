from datetime import datetime
from typing import Any

from dash import Input, Output, State, html

import dash_antd_components as dac
from dash_antd_components.Icon import IconName

from ..spec import DemoSpec

CUSTOM_TRIGGER_CALLBACK = """
@app.callback(
    Output("layout-custom-sider", "collapsed"),
    Output("layout-custom-trigger-button", "icon"),
    Input("layout-custom-trigger-button", "n_clicks"),
    State("layout-custom-sider", "collapsed"),
    prevent_initial_call=True,
)
def toggle_custom_sider(_, collapsed):
    collapsed = not collapsed
    icon = "menu-unfold-outlined" if collapsed else "menu-fold-outlined"
    return collapsed, dac.Icon(icon=icon)
"""


RESPONSIVE_CALLBACK = """
@app.callback(
    Output("layout-responsive-state", "children"),
    Input("layout-responsive-sider", "breakpointBroken"),
    Input("layout-responsive-sider", "collapsed"),
    Input("layout-responsive-sider", "collapseType"),
)
def show_responsive_state(broken, collapsed, collapse_type):
    return f"breakpoint: {broken}, collapsed: {collapsed}, type: {collapse_type or '-'}"
"""


OVERLAY_CALLBACK = """
@app.callback(
    Output("layout-overlay-sider", "trigger"),
    Input("layout-overlay-sider", "collapsed"),
)
def update_overlay_trigger(collapsed):
    icon = "menu-unfold-outlined" if collapsed else "menu-fold-outlined"
    return dac.Icon(icon=icon)
"""


def basic():
    header_style = {
        "textAlign": "center",
        "color": "#fff",
        "height": 64,
        "paddingInline": 48,
        "lineHeight": "64px",
        "backgroundColor": "#4096ff",
    }
    content_style = {
        "textAlign": "center",
        "minHeight": 120,
        "lineHeight": "120px",
        "color": "#fff",
        "backgroundColor": "#0958d9",
    }
    sider_style = {
        "textAlign": "center",
        "lineHeight": "120px",
        "color": "#fff",
        "backgroundColor": "#1677ff",
    }
    footer_style = {
        "textAlign": "center",
        "color": "#fff",
        "backgroundColor": "#4096ff",
    }
    layout_style = {
        "borderRadius": 8,
        "overflow": "hidden",
        "width": "calc(50% - 8px)",
        "maxWidth": "calc(50% - 8px)",
    }
    return dac.Flex(
        [
            dac.Layout(
                [
                    dac.Header("Header", style=header_style),
                    dac.Content("Content", style=content_style),
                    dac.Footer("Footer", style=footer_style),
                ],
                style=layout_style,
            ),
            dac.Layout(
                [
                    dac.Header("Header", style=header_style),
                    dac.Layout(
                        [
                            dac.Sider("Sider", width="25%", style=sider_style),
                            dac.Content("Content", style=content_style),
                        ]
                    ),
                    dac.Footer("Footer", style=footer_style),
                ],
                style=layout_style,
            ),
            dac.Layout(
                [
                    dac.Header("Header", style=header_style),
                    dac.Layout(
                        [
                            dac.Content("Content", style=content_style),
                            dac.Sider("Sider", width="25%", style=sider_style),
                        ]
                    ),
                    dac.Footer("Footer", style=footer_style),
                ],
                style=layout_style,
            ),
            dac.Layout(
                [
                    dac.Sider("Sider", width="25%", style=sider_style),
                    dac.Layout(
                        [
                            dac.Header("Header", style=header_style),
                            dac.Content("Content", style=content_style),
                            dac.Footer("Footer", style=footer_style),
                        ]
                    ),
                ],
                hasSider=True,
                style=layout_style,
            ),
        ],
        gap="medium",
        wrap=True,
    )


def top():
    items = [{"key": str(index + 1), "label": f"nav {index + 1}"} for index in range(15)]
    current_year = datetime.now().year
    return dac.Layout(
        [
            dac.Header(
                [
                    html.Div(style={"width": 32, "height": 32, "marginInlineEnd": 24}),
                    dac.Menu(
                        items=items,
                        theme="dark",
                        mode="horizontal",
                        defaultSelectedKeys=["2"],
                        style={"flex": 1, "minWidth": 0},
                    ),
                ],
                style={"display": "flex", "alignItems": "center"},
            ),
            dac.Content(
                [
                    dac.Breadcrumb(
                        items=[{"title": "首页"}, {"title": "列表"}, {"title": "应用"}], style={"margin": "16px 0"}
                    ),
                    html.Div(
                        "Content",
                        style={"minHeight": 280, "padding": 24, "borderRadius": 8},
                        className="bg-white dark:bg-[#141414]",
                    ),
                ],
                style={"padding": "0 48px"},
            ),
            dac.Footer(
                f"Ant Design ©{current_year} Created by Ant UED",
                style={"textAlign": "center"},
            ),
        ]
    )


def top_side():
    icons: tuple[IconName, ...] = ("user-outlined", "laptop-outlined", "notification-outlined")
    items1 = [{"key": str(index), "label": f"nav {index}"} for index in range(1, 4)]
    items2 = []
    for index, icon in enumerate(icons):
        section = index + 1
        items2.append(
            {
                "key": f"sub{section}",
                "icon": dac.Icon(icon=icon),
                "label": f"subnav {section}",
                "children": [
                    {"key": str(index * 4 + item + 1), "label": f"option{index * 4 + item + 1}"} for item in range(4)
                ],
            }
        )
    current_year = datetime.now().year
    return dac.Layout(
        [
            dac.Header(
                [
                    html.Div(style={"width": 32, "height": 32, "marginInlineEnd": 24}),
                    dac.Menu(
                        items=items1,
                        theme="dark",
                        mode="horizontal",
                        defaultSelectedKeys=["2"],
                        style={"flex": 1, "minWidth": 0},
                    ),
                ],
                style={"display": "flex", "alignItems": "center"},
            ),
            html.Div(
                [
                    dac.Breadcrumb(
                        items=[{"title": "首页"}, {"title": "列表"}, {"title": "应用"}], style={"margin": "16px 0"}
                    ),
                    dac.Layout(
                        [
                            dac.Sider(
                                dac.Menu(
                                    items=items2,
                                    mode="inline",
                                    defaultSelectedKeys=["1"],
                                    defaultOpenKeys=["sub1"],
                                    style={"height": "100%"},
                                ),
                                width=200,
                                style={"background": "var(--ant-color-bg-container)"},
                            ),
                            dac.Content("Content", style={"minHeight": 280, "padding": "0 24px"}),
                        ],
                        hasSider=True,
                        style={
                            "padding": "24px 0",
                            "background": "var(--ant-color-bg-container)",
                            "borderRadius": 8,
                        },
                    ),
                ],
                style={"padding": "0 48px"},
            ),
            dac.Footer(
                f"Ant Design ©{current_year} Created by Ant UED",
                style={"textAlign": "center"},
            ),
        ]
    )


def top_side_full():
    icons: tuple[IconName, ...] = ("user-outlined", "laptop-outlined", "notification-outlined")
    items1 = [{"key": str(index), "label": f"nav {index}"} for index in range(1, 4)]
    items2 = []
    for index, icon in enumerate(icons):
        section = index + 1
        items2.append(
            {
                "key": f"sub{section}",
                "icon": dac.Icon(icon=icon),
                "label": f"subnav {section}",
                "children": [
                    {"key": str(index * 4 + item + 1), "label": f"option{index * 4 + item + 1}"} for item in range(4)
                ],
            }
        )
    return dac.Layout(
        [
            dac.Header(
                [
                    html.Div(style={"width": 32, "height": 32, "marginInlineEnd": 24}),
                    dac.Menu(
                        items=items1,
                        theme="dark",
                        mode="horizontal",
                        defaultSelectedKeys=["2"],
                        style={"flex": 1, "minWidth": 0},
                    ),
                ],
                style={"display": "flex", "alignItems": "center"},
            ),
            dac.Layout(
                [
                    dac.Sider(
                        dac.Menu(
                            items=items2,
                            mode="inline",
                            defaultSelectedKeys=["1"],
                            defaultOpenKeys=["sub1"],
                            style={"height": "100%", "borderInlineEnd": 0},
                        ),
                        width=200,
                        theme="light",
                        className="bg-white dark:bg-[#141414]",
                    ),
                    dac.Layout(
                        [
                            dac.Breadcrumb(
                                items=[{"title": "首页"}, {"title": "列表"}, {"title": "应用"}],
                                style={"margin": "16px 0"},
                            ),
                            dac.Content(
                                "Content",
                                style={"padding": 24, "margin": 0, "minHeight": 280, "borderRadius": 8},
                                className="bg-white dark:bg-[#141414]",
                            ),
                        ],
                        style={"padding": "0 24px 24px"},
                    ),
                ],
                hasSider=True,
            ),
        ]
    )


def side():
    current_year = datetime.now().year
    items = [
        {"key": "1", "icon": dac.Icon(icon="pie-chart-outlined"), "label": "Option 1"},
        {"key": "2", "icon": dac.Icon(icon="desktop-outlined"), "label": "Option 2"},
        {
            "key": "sub1",
            "icon": dac.Icon(icon="user-outlined"),
            "label": "User",
            "children": [
                {"key": "3", "label": "Tom"},
                {"key": "4", "label": "Bill"},
                {"key": "5", "label": "Alex"},
            ],
        },
        {
            "key": "sub2",
            "icon": dac.Icon(icon="team-outlined"),
            "label": "Team",
            "children": [
                {"key": "6", "label": "Team 1"},
                {"key": "8", "label": "Team 2"},
            ],
        },
        {"key": "9", "icon": dac.Icon(icon="file-outlined"), "label": "Files"},
    ]
    return dac.Layout(
        [
            dac.Sider(
                [
                    html.Div(style={"height": 32, "margin": 16}),
                    dac.Menu(
                        items=items,
                        theme="dark",
                        mode="inline",
                        defaultSelectedKeys=["1"],
                    ),
                ],
                id="layout-side-sider",
                collapsible=True,
                collapsed=False,
                className="relative [&_.ant-layout-sider-trigger]:!absolute",
            ),
            dac.Layout(
                [
                    dac.Header(
                        style={"padding": 0},
                        className="bg-white dark:bg-[#141414]",
                    ),
                    dac.Content(
                        [
                            dac.Breadcrumb(
                                items=[{"title": "User"}, {"title": "Bill"}],
                                style={"margin": "16px 0"},
                            ),
                            html.Div(
                                "Bill is a cat.",
                                style={"padding": 24, "minHeight": 360, "borderRadius": 8},
                                className="bg-white dark:bg-[#141414]",
                            ),
                        ],
                        style={"margin": "0 16px"},
                    ),
                    dac.Footer(
                        f"Ant Design ©{current_year} Created by Ant UED",
                        style={"textAlign": "center"},
                    ),
                ]
            ),
        ],
        hasSider=True,
        style={"minHeight": 360},
    )


def custom_trigger():
    icons: tuple[IconName, ...] = ("user-outlined", "video-camera-outlined", "upload-outlined")
    items = [
        {"key": str(index), "icon": dac.Icon(icon=icon), "label": f"nav {index}"} for index, icon in enumerate(icons, 1)
    ]
    return dac.Layout(
        [
            dac.Sider(
                [
                    html.Div(style={"height": 32, "margin": 16}),
                    dac.Menu(
                        items=items,
                        theme="dark",
                        mode="inline",
                        defaultSelectedKeys=["1"],
                    ),
                ],
                id="layout-custom-sider",
                trigger=None,
                collapsible=True,
                collapsed=False,
            ),
            dac.Layout(
                [
                    dac.Header(
                        dac.Button(
                            id="layout-custom-trigger-button",
                            type="text",
                            icon=dac.Icon(icon="menu-fold-outlined"),
                            style={"width": 64, "height": 64, "fontSize": 16},
                        ),
                        style={"padding": 0},
                        className="bg-white dark:bg-[#141414]",
                    ),
                    dac.Content(
                        "Content",
                        style={
                            "margin": "24px 16px",
                            "padding": 24,
                            "minHeight": 280,
                            "borderRadius": 8,
                        },
                        className="bg-white dark:bg-[#141414]",
                    ),
                ]
            ),
        ],
        hasSider=True,
        style={"minHeight": 360},
    )


def collapsible_overlay():
    current_year = datetime.now().year
    icons: tuple[IconName, ...] = ("pie-chart-outlined", "desktop-outlined", "team-outlined", "file-outlined")
    items = [
        {"key": str(index), "icon": dac.Icon(icon=icon), "label": f"nav {index}"} for index, icon in enumerate(icons, 1)
    ]
    return dac.Layout(
        [
            dac.Sider(
                [
                    html.Div(style={"height": 32, "margin": 16}),
                    dac.Menu(
                        items=items,
                        theme="dark",
                        mode="inline",
                        defaultSelectedKeys=["1"],
                    ),
                ],
                id="layout-overlay-sider",
                collapsible=True,
                collapsed=False,
                collapsedWidth="0",
                trigger=dac.Icon(icon="menu-fold-outlined"),
                style={
                    "position": "absolute",
                    "top": 0,
                    "bottom": 0,
                    "insetInlineStart": 0,
                    "zIndex": 10,
                },
                className="[&_.ant-layout-sider-trigger]:absolute!",
            ),
            dac.Layout(
                [
                    dac.Header(
                        style={"padding": 0},
                        className="bg-white dark:bg-[#141414]",
                    ),
                    dac.Content(
                        html.Div(
                            "Content keeps its full width when the sider overlays it.",
                            style={"padding": 24, "minHeight": 240, "borderRadius": 8},
                            className="bg-white dark:bg-[#141414]",
                        ),
                        style={"margin": "24px 16px 0"},
                    ),
                    dac.Footer(
                        f"Ant Design ©{current_year} Created by Ant UED",
                        style={"textAlign": "center"},
                    ),
                ]
            ),
        ],
        style={"position": "relative", "minHeight": 360},
    )


def responsive():
    current_year = datetime.now().year
    icons: tuple[IconName, ...] = ("user-outlined", "video-camera-outlined", "upload-outlined", "user-outlined")
    items = [
        {"key": str(index), "icon": dac.Icon(icon=icon), "label": f"nav {index}"} for index, icon in enumerate(icons, 1)
    ]
    return dac.Layout(
        [
            dac.Sider(
                [
                    html.Div(style={"height": 32, "margin": 16}),
                    dac.Menu(
                        items=items,
                        theme="dark",
                        mode="inline",
                        defaultSelectedKeys=["4"],
                    ),
                ],
                id="layout-responsive-sider",
                breakpoint="lg",
                collapsedWidth="0",
                className="relative [&_.ant-layout-sider-zero-width-trigger]:!absolute",
            ),
            dac.Layout(
                [
                    dac.Header(
                        style={"padding": 0},
                        className="bg-white dark:bg-[#141414]",
                    ),
                    dac.Content(
                        [
                            html.Div(
                                "content",
                                style={"padding": 24, "minHeight": 360, "borderRadius": 8},
                                className="bg-white dark:bg-[#141414]",
                            ),
                            dac.Text(id="layout-responsive-state", type="secondary"),
                        ],
                        style={"margin": "24px 16px 0"},
                    ),
                    dac.Footer(
                        f"Ant Design ©{current_year} Created by Ant UED",
                        style={"textAlign": "center"},
                    ),
                ]
            ),
        ],
        hasSider=True,
        style={"minHeight": 360},
    )


def fixed_header():
    current_year = datetime.now().year
    items = [{"key": str(index), "label": f"nav {index}"} for index in range(1, 4)]
    return html.Div(
        dac.Layout(
            [
                dac.Header(
                    [
                        html.Div(style={"width": 32, "height": 32, "marginInlineEnd": 24}),
                        dac.Menu(
                            items=items,
                            theme="dark",
                            mode="horizontal",
                            defaultSelectedKeys=["2"],
                            style={"flex": 1, "minWidth": 0},
                        ),
                    ],
                    style={
                        "position": "sticky",
                        "top": 0,
                        "zIndex": 1,
                        "width": "100%",
                        "display": "flex",
                        "alignItems": "center",
                    },
                ),
                dac.Content(
                    [
                        dac.Breadcrumb(
                            items=[{"title": "首页"}, {"title": "列表"}, {"title": "应用"}],
                            style={"margin": "16px 0"},
                        ),
                        html.Div(
                            "Content",
                            style={"padding": 24, "minHeight": 380, "borderRadius": 8},
                            className="bg-white dark:bg-[#141414]",
                        ),
                    ],
                    style={"padding": "0 48px"},
                ),
                dac.Footer(
                    f"Ant Design ©{current_year} Created by Ant UED",
                    style={"textAlign": "center"},
                ),
            ]
        ),
        style={"height": 360, "overflow": "auto"},
    )


def fixed_sider():
    current_year = datetime.now().year
    icons: tuple[IconName, ...] = (
        "user-outlined",
        "video-camera-outlined",
        "upload-outlined",
        "bar-chart-outlined",
        "cloud-outlined",
        "appstore-outlined",
        "team-outlined",
        "shop-outlined",
    )
    items = [
        {"key": str(index), "icon": dac.Icon(icon=icon), "label": f"nav {index}"} for index, icon in enumerate(icons, 1)
    ]
    long_content: list[Any] = [html.P("long content")]
    for index in range(100):
        long_content.extend(["more" if index % 20 == 0 and index else "...", html.Br()])

    return html.Div(
        dac.Layout(
            [
                dac.Sider(
                    [
                        html.Div(style={"height": 32, "margin": 16}),
                        dac.Menu(
                            items=items,
                            theme="dark",
                            mode="inline",
                            defaultSelectedKeys=["4"],
                        ),
                    ],
                    style={
                        "overflow": "auto",
                        "height": "100%",
                        "position": "sticky",
                        "insetInlineStart": 0,
                        "top": 0,
                        "scrollbarWidth": "thin",
                        "scrollbarGutter": "stable",
                    },
                ),
                dac.Layout(
                    [
                        dac.Header(
                            style={"padding": 0},
                            className="bg-white dark:bg-[#141414]",
                        ),
                        dac.Content(
                            html.Div(
                                long_content,
                                style={"padding": 24, "textAlign": "center", "borderRadius": 8},
                                className="bg-white dark:bg-[#141414]",
                            ),
                            style={"margin": "24px 16px 0", "overflow": "initial"},
                        ),
                        dac.Footer(
                            f"Ant Design ©{current_year} Created by Ant UED",
                            style={"textAlign": "center"},
                        ),
                    ]
                ),
            ],
            hasSider=True,
        ),
        style={"height": 360, "overflow": "auto"},
    )


DEMOS = (
    DemoSpec("layout-basic", "layout", "基本结构", "典型的页面布局结构", basic, wide=True),
    DemoSpec("layout-top", "layout", "上中下布局", "最基本的上中下布局", top, wide=True),
    DemoSpec("layout-top-side", "layout", "顶部-侧边布局", "拥有顶部导航及侧边栏的页面布局", top_side, wide=True),
    DemoSpec(
        "layout-top-side-full", "layout", "顶部-侧边布局-通栏", "顶部导航与侧边栏通栏展示", top_side_full, wide=True
    ),
    DemoSpec("layout-side", "layout", "侧边布局", "可折叠的两栏式侧边布局", side, wide=True),
    DemoSpec(
        "layout-custom-trigger",
        "layout",
        "自定义触发器",
        "设置 trigger=None 隐藏默认触发器并自行控制折叠状态",
        custom_trigger,
        python_callback=CUSTOM_TRIGGER_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "layout-collapsible-overlay",
        "layout",
        "折叠覆盖布局",
        "侧边栏以覆盖方式展开，collapsedWidth=0 时显示特殊触发器",
        collapsible_overlay,
        python_callback=OVERLAY_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "layout-responsive",
        "layout",
        "响应式布局",
        "设置 breakpoint 后在断点变化时折叠侧边栏并更新 Dash 回调属性",
        responsive,
        python_callback=RESPONSIVE_CALLBACK,
        wide=True,
    ),
    DemoSpec("layout-fixed-header", "layout", "固定头部", "滚动内容时固定 Header", fixed_header, wide=True),
    DemoSpec("layout-fixed-sider", "layout", "固定侧边栏", "滚动内容时固定 Sider", fixed_sider, wide=True),
)


def register_callbacks(app):
    @app.callback(
        Output("layout-custom-sider", "collapsed"),
        Output("layout-custom-trigger-button", "icon"),
        Input("layout-custom-trigger-button", "n_clicks"),
        State("layout-custom-sider", "collapsed"),
        prevent_initial_call=True,
    )
    def toggle_custom_sider(_, collapsed):
        collapsed = not collapsed
        icon = "menu-unfold" if collapsed else "menu-fold"
        return collapsed, dac.Icon(icon=(icon) + "-outlined")

    @app.callback(
        Output("layout-responsive-state", "children"),
        inputs={
            "broken": Input("layout-responsive-sider", "breakpointBroken"),
            "collapsed": Input("layout-responsive-sider", "collapsed"),
            "collapse_type": Input("layout-responsive-sider", "collapseType"),
        },
    )
    def show_responsive_state(broken, collapsed, collapse_type):
        return f"breakpoint: {broken}, collapsed: {collapsed}, type: {collapse_type or '-'}"

    @app.callback(Output("layout-overlay-sider", "trigger"), Input("layout-overlay-sider", "collapsed"))
    def update_overlay_trigger(collapsed):
        icon = "menu-unfold" if collapsed else "menu-fold"
        return dac.Icon(icon=(icon) + "-outlined")
