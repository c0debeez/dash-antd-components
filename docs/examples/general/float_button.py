from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return html.Div(
        [
            dac.Text("n_clicks: 0", id="float-button-basic-output", type="secondary"),
            dac.FloatButton(
                id="float-button-basic-trigger",
                style={"position": "absolute", "insetInlineEnd": 24, "bottom": 24},
            ),
        ],
        className=(
            "relative h-64 overflow-hidden rounded-lg border border-solid border-slate-200 "
            "bg-slate-50 p-4 dark:border-[#303030] dark:bg-[#1f1f1f]"
        ),
    )


def debounce():
    return html.Div(
        [
            html.Div(
                dac.FloatButton(
                    id="float-button-debounce-trigger",
                    type="primary",
                    debounce=500,
                    tooltip="快速连续点击",
                    style={"position": "absolute", "insetInlineEnd": 24, "bottom": 24},
                ),
                className="relative h-64 overflow-hidden p-4",
            ),
            dac.Text("n_clicks: 0", id="float-button-debounce-output", type="secondary"),
        ],
        className=(
            "relative overflow-hidden rounded-lg border border-solid border-slate-200 "
            "bg-slate-50 dark:border-[#303030] dark:bg-[#1f1f1f]"
        ),
    )


def button_type():
    return html.Div(
        [
            dac.FloatButton(
                icon=dac.Icon(icon="QuestionCircleOutlined"),
                type="primary",
                style={"position": "absolute", "insetInlineEnd": 24, "bottom": 24},
            ),
            dac.FloatButton(
                icon=dac.Icon(icon="QuestionCircleOutlined"),
                type="default",
                style={"position": "absolute", "insetInlineEnd": 94, "bottom": 24},
            ),
        ],
        className=(
            "relative h-64 overflow-hidden rounded-lg border border-solid border-slate-200 "
            "bg-slate-50 dark:border-[#303030] dark:bg-[#1f1f1f]"
        ),
    )


def shape():
    return html.Div(
        [
            dac.FloatButton(
                shape="circle",
                type="primary",
                icon=dac.Icon(icon="CustomerServiceOutlined"),
                style={"position": "absolute", "insetInlineEnd": 94, "bottom": 24},
            ),
            dac.FloatButton(
                shape="square",
                type="primary",
                icon=dac.Icon(icon="CustomerServiceOutlined"),
                style={"position": "absolute", "insetInlineEnd": 24, "bottom": 24},
            ),
        ],
        className=(
            "relative h-64 overflow-hidden rounded-lg border border-solid border-slate-200 "
            "bg-slate-50 dark:border-[#303030] dark:bg-[#1f1f1f]"
        ),
    )


def content():
    return html.Div(
        [
            dac.FloatButton(
                icon=dac.Icon(icon="FileTextOutlined"),
                content="HELP INFO",
                shape="square",
                style={"position": "absolute", "insetInlineEnd": 24, "bottom": 24},
            ),
            dac.FloatButton(
                content="HELP INFO",
                shape="square",
                style={"position": "absolute", "insetInlineEnd": 94, "bottom": 24},
            ),
            dac.FloatButton(
                icon=dac.Icon(icon="FileTextOutlined"),
                content="HELP",
                shape="square",
                style={"position": "absolute", "insetInlineEnd": 164, "bottom": 24},
            ),
        ],
        className=(
            "relative h-64 overflow-hidden rounded-lg border border-solid border-slate-200 "
            "bg-slate-50 dark:border-[#303030] dark:bg-[#1f1f1f]"
        ),
    )


def tooltip():
    return html.Div(
        [
            dac.FloatButton(
                tooltip="Since 5.25.0+",
                style={"position": "absolute", "insetInlineEnd": 24, "bottom": 108},
            ),
            dac.FloatButton(
                tooltip=html.Div("Documents"),
                style={"position": "absolute", "insetInlineEnd": 24, "bottom": 24},
            ),
        ],
        className=(
            "relative h-64 overflow-hidden rounded-lg border border-solid border-slate-200 "
            "bg-slate-50 dark:border-[#303030] dark:bg-[#1f1f1f]"
        ),
    )


def group():
    return html.Div(
        [
            dac.FloatButtonGroup(
                [
                    dac.FloatButton(icon=dac.Icon(icon="QuestionCircleOutlined")),
                    dac.FloatButton(),
                    dac.BackTop(visibilityHeight=0),
                ],
                shape="circle",
                style={"position": "absolute", "insetInlineEnd": 24, "bottom": 24},
            ),
            dac.FloatButtonGroup(
                [
                    dac.FloatButton(icon=dac.Icon(icon="QuestionCircleOutlined")),
                    dac.FloatButton(),
                    dac.FloatButton(icon=dac.Icon(icon="SyncOutlined")),
                    dac.BackTop(visibilityHeight=0),
                ],
                shape="square",
                style={"position": "absolute", "insetInlineEnd": 94, "bottom": 24},
            ),
        ],
        className=(
            "relative h-64 overflow-hidden rounded-lg border border-solid border-slate-200 "
            "bg-slate-50 dark:border-[#303030] dark:bg-[#1f1f1f]"
        ),
    )


def group_menu():
    return html.Div(
        [
            dac.Space(
                [
                    dac.Text("click open: False", id="float-button-menu-output", type="secondary"),
                    dac.Text("hover open: False", id="float-button-menu-hover-output", type="secondary"),
                ],
                wrap=True,
            ),
            dac.FloatButtonGroup(
                [
                    dac.FloatButton(),
                    dac.FloatButton(icon=dac.Icon(icon="CommentOutlined")),
                ],
                id="float-button-menu-click",
                trigger="click",
                type="primary",
                style={"position": "absolute", "insetInlineEnd": 24, "bottom": 24},
            ),
            dac.FloatButtonGroup(
                [
                    dac.FloatButton(),
                    dac.FloatButton(icon=dac.Icon(icon="CommentOutlined")),
                ],
                id="float-button-menu-hover",
                trigger="hover",
                type="primary",
                style={"position": "absolute", "insetInlineEnd": 94, "bottom": 24},
            ),
        ],
        className=(
            "relative h-64 overflow-hidden rounded-lg border border-solid border-slate-200 "
            "bg-slate-50 p-4 dark:border-[#303030] dark:bg-[#1f1f1f]"
        ),
    )


def controlled():
    return html.Div(
        [
            dac.Switch(id="float-button-controlled-switch", checked=True, checkedChildren="open"),
            dac.FloatButtonGroup(
                [dac.FloatButton(), dac.FloatButton(), dac.FloatButton(icon=dac.Icon(icon="CommentOutlined"))],
                id="float-button-controlled-circle",
                open=True,
                trigger="click",
                style={"position": "absolute", "insetInlineEnd": 24, "bottom": 24},
            ),
            dac.FloatButtonGroup(
                [dac.FloatButton(), dac.FloatButton(), dac.FloatButton(icon=dac.Icon(icon="CommentOutlined"))],
                id="float-button-controlled-square",
                open=True,
                shape="square",
                trigger="click",
                style={"position": "absolute", "insetInlineEnd": 88, "bottom": 24},
            ),
        ],
        className=(
            "relative h-64 overflow-hidden rounded-lg border border-solid border-slate-200 "
            "bg-slate-50 p-4 dark:border-[#303030] dark:bg-[#1f1f1f]"
        ),
    )


def placement():
    placements = (
        ("top", "25%", 40),
        ("right", "40%", 105),
        ("bottom", "60%", 170),
        ("left", "75%", 105),
    )
    return html.Div(
        [
            dac.FloatButtonGroup(
                [dac.FloatButton(), dac.FloatButton(icon=dac.Icon(icon="CommentOutlined"))],
                trigger="click",
                placement=placement_name,
                tooltip=placement_name,
                style={
                    "position": "absolute",
                    "insetInlineEnd": inline_end,
                    "bottom": bottom,
                },
            )
            for placement_name, inline_end, bottom in placements
        ],
        className=(
            "relative h-64 overflow-hidden rounded-lg border border-solid border-slate-200 "
            "bg-slate-50 dark:border-[#303030] dark:bg-[#1f1f1f]"
        ),
    )


def badge():
    return html.Div(
        [
            dac.FloatButton(
                shape="circle",
                badge={"dot": True},
                style={"position": "absolute", "insetInlineEnd": 164, "bottom": 24},
            ),
            dac.FloatButtonGroup(
                [
                    dac.FloatButton(tooltip="custom badge color", badge={"count": 5, "color": "blue"}),
                    dac.FloatButton(badge={"count": 5}),
                ],
                shape="circle",
                style={"position": "absolute", "insetInlineEnd": 94, "bottom": 24},
            ),
            dac.FloatButtonGroup(
                [
                    dac.FloatButton(badge={"count": 12}, icon=dac.Icon(icon="QuestionCircleOutlined")),
                    dac.FloatButton(badge={"count": 123, "overflowCount": 999}),
                    dac.BackTop(visibilityHeight=0),
                ],
                shape="circle",
                style={"position": "absolute", "insetInlineEnd": 24, "bottom": 24},
            ),
        ],
        className=(
            "relative h-64 overflow-hidden rounded-lg border border-solid border-slate-200 "
            "bg-slate-50 dark:border-[#303030] dark:bg-[#1f1f1f]"
        ),
    )


def back_top():
    return html.Div(
        [
            html.Div(
                [
                    *[html.P("Scroll to bottom") for _ in range(18)],
                    dac.BackTop(
                        id="float-button-back-top-trigger",
                        target="#float-button-back-top-scroll",
                        visibilityHeight=80,
                        style={"position": "absolute", "insetInlineEnd": 24, "bottom": 24},
                    ),
                ],
                id="float-button-back-top-scroll",
                className="h-64 overflow-y-auto p-4",
            ),
            dac.Text("n_clicks: 0", id="float-button-back-top-output", type="secondary"),
        ],
        className=(
            "relative overflow-hidden rounded-lg border border-solid border-slate-200 "
            "bg-slate-50 dark:border-[#303030] dark:bg-[#1f1f1f]"
        ),
    )


DEMOS = (
    DemoSpec(
        "float-button-basic",
        "float-button",
        "基本",
        "最简单的用法，并通过 n_clicks 监听点击。",
        basic,
        python_callback="""
@app.callback(
    Output("float-button-basic-output", "children"),
    Input("float-button-basic-trigger", "n_clicks"),
)
def show_basic_clicks(n_clicks):
    return f"n_clicks: {n_clicks or 0}"
""",
    ),
    DemoSpec("float-button-type", "float-button", "类型", "通过 type 改变悬浮按钮的类型。", button_type),
    DemoSpec("float-button-shape", "float-button", "形状", "通过 shape 设置不同的形状。", shape),
    DemoSpec(
        "float-button-content",
        "float-button",
        "含有文字的悬浮按钮",
        "通过 content 设置文字内容，仅在 shape='square' 时支持。",
        content,
    ),
    DemoSpec("float-button-tooltip", "float-button", "气泡卡片", "通过 tooltip 显示气泡卡片。", tooltip),
    DemoSpec("float-button-group", "float-button", "悬浮按钮组", "使用 FloatButtonGroup 组合多个按钮。", group),
    DemoSpec(
        "float-button-group-menu",
        "float-button",
        "菜单模式",
        "trigger 支持 click 和 hover，并可通过 open 监听展开状态。",
        group_menu,
        python_callback="""
@app.callback(
    Output("float-button-menu-output", "children"),
    Output("float-button-menu-hover-output", "children"),
    Input("float-button-menu-click", "open"),
    Input("float-button-menu-hover", "open"),
)
def show_menu_open(click_open, hover_open):
    return f"click open: {bool(click_open)}", f"hover open: {bool(hover_open)}"
""",
    ),
    DemoSpec(
        "float-button-controlled",
        "float-button",
        "受控模式",
        "open 需要与 trigger 配合，通过 Dash 回调控制展开状态。",
        controlled,
        python_callback="""
@app.callback(
    Output("float-button-controlled-circle", "open"),
    Output("float-button-controlled-square", "open"),
    Input("float-button-controlled-switch", "checked"),
)
def control_groups(is_open):
    return is_open, is_open
""",
    ),
    DemoSpec(
        "float-button-placement",
        "float-button",
        "弹出方向",
        "placement 支持 top、right、bottom 和 left。",
        placement,
    ),
    DemoSpec("float-button-badge", "float-button", "徽标数", "为悬浮按钮附加数字或圆点徽标。", badge),
    DemoSpec(
        "float-button-back-top",
        "float-button",
        "返回顶部",
        "滚动示例区域后，使用 BackTop 返回区域顶部。",
        back_top,
        python_callback="""
@app.callback(
    Output("float-button-back-top-output", "children"),
    Input("float-button-back-top-trigger", "n_clicks"),
)
def show_back_top_clicks(n_clicks):
    return f"n_clicks: {n_clicks or 0}"
""",
    ),
    DemoSpec(
        "float-button-debounce",
        "float-button",
        "点击防抖",
        "快速连续点击只会在 500ms 防抖周期结束后更新一次 n_clicks。",
        debounce,
        python_callback="""
@app.callback(
    Output("float-button-debounce-output", "children"),
    Input("float-button-debounce-trigger", "n_clicks"),
)
def show_debounced_clicks(n_clicks):
    return f"n_clicks: {n_clicks or 0}"
""",
        source="dash",
        column="right",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("float-button-basic-output", "children"),
        Input("float-button-basic-trigger", "n_clicks"),
    )
    def show_basic_clicks(n_clicks):
        return f"n_clicks: {n_clicks or 0}"

    @app.callback(
        Output("float-button-menu-output", "children"),
        Output("float-button-menu-hover-output", "children"),
        Input("float-button-menu-click", "open"),
        Input("float-button-menu-hover", "open"),
    )
    def show_menu_open(click_open, hover_open):
        return f"click open: {bool(click_open)}", f"hover open: {bool(hover_open)}"

    @app.callback(
        Output("float-button-controlled-circle", "open"),
        Output("float-button-controlled-square", "open"),
        Input("float-button-controlled-switch", "checked"),
    )
    def control_groups(is_open):
        return is_open, is_open

    @app.callback(
        Output("float-button-back-top-output", "children"),
        Input("float-button-back-top-trigger", "n_clicks"),
    )
    def show_back_top_clicks(n_clicks):
        return f"n_clicks: {n_clicks or 0}"

    @app.callback(
        Output("float-button-debounce-output", "children"),
        Input("float-button-debounce-trigger", "n_clicks"),
    )
    def show_debounced_clicks(n_clicks):
        return f"n_clicks: {n_clicks or 0}"
