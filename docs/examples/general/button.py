from __future__ import annotations

from dash import ALL, Input, Output, State, ctx, html

import dash_antd_components as dac

from ..spec import DemoSpec

ICON_PLACEMENT_CALLBACK = """app.clientside_callback(
    "function(value, ids) { return (ids || []).map(() => value); }",
    Output({"type": "button-icon-placement-demo", "index": ALL}, "iconPlacement"),
    Input("button-icon-placement-control", "value"),
    State({"type": "button-icon-placement-demo", "index": ALL}, "id"),
)"""

SIZE_CALLBACK = """app.clientside_callback(
    "function(value, ids) { return (ids || []).map(() => value); }",
    Output({"type": "button-size-demo", "index": ALL}, "size"),
    Input("button-size-control", "value"),
    State({"type": "button-size-demo", "index": ALL}, "id"),
)"""

LOADING_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.button = dacfuncs.button || {};

dacfuncs.button.showLoading = function (_payload, options) {
    var id = options && options.id;
    if (!id || !window.dash_clientside || !window.dash_clientside.set_props) {
        return;
    }

    window.dash_clientside.set_props(id, { loading: true });
    window.setTimeout(function () {
        window.dash_clientside.set_props(id, { loading: false });
    }, 3000);
};"""

MULTIPLE_CALLBACK = '''@app.callback(
    Output("button-multiple-output", "children"),
    Input("button-multiple-primary", "n_clicks"),
    Input("button-multiple-secondary", "n_clicks"),
    Input("button-multiple-actions", "n_clicks"),
    Input("button-multiple-menu", "n_clicks"),
    State("button-multiple-menu", "activeKey"),
    prevent_initial_call=True,
)
def show_multiple_click(_primary, _secondary, _actions, _menu, active_key):
    if ctx.triggered_id == "button-multiple-menu":
        labels = {"1": "1st item", "2": "2nd item", "3": "3rd item"}
        return f"Clicked: {labels.get(active_key, active_key)}"
    labels = {
        "button-multiple-primary": "primary",
        "button-multiple-secondary": "secondary",
        "button-multiple-actions": "Actions",
    }
    return f"Clicked: {labels[ctx.triggered_id]}"'''


def basic():
    return dac.Flex(
        [
            dac.Button("Primary Button", type="primary"),
            dac.Button("Default Button"),
            dac.Button("Dashed Button", type="dashed"),
            dac.Button("Text Button", type="text"),
            dac.Button("Link Button", type="link"),
        ],
        gap="small",
        wrap=True,
    )


def color_variant():
    variants = ["solid", "outlined", "dashed", "filled", "text", "link"]
    return dac.Flex(
        [
            dac.Flex(
                [dac.Button(variant.title(), color=color, variant=variant) for variant in variants],
                gap="small",
                wrap=True,
            )
            for color in ["default", "primary", "danger", "pink", "purple", "cyan"]
        ],
        vertical=True,
        gap="small",
    )


def icon():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Tooltip(
                        dac.Button(type="primary", shape="circle", icon=dac.Icon(icon="SearchOutlined")),
                        title="search",
                    ),
                    dac.Button("A", type="primary", shape="circle"),
                    dac.Button("Search", type="primary", icon=dac.Icon(icon="SearchOutlined")),
                    dac.Tooltip(
                        dac.Button(shape="circle", icon=dac.Icon(icon="SearchOutlined")), title="search"
                    ),
                    dac.Button("Search", icon=dac.Icon(icon="SearchOutlined")),
                ],
                gap="small",
                wrap=True,
            ),
            dac.Flex(
                [
                    dac.Tooltip(
                        dac.Button(shape="circle", icon=dac.Icon(icon="SearchOutlined")), title="search"
                    ),
                    dac.Button("Search", type="text", icon=dac.Icon(icon="SearchOutlined")),
                    dac.Tooltip(
                        dac.Button(type="dashed", shape="circle", icon=dac.Icon(icon="SearchOutlined")),
                        title="search",
                    ),
                    dac.Button("Search", type="dashed", icon=dac.Icon(icon="SearchOutlined")),
                    dac.Button(
                        icon=dac.Icon(icon="SearchOutlined"),
                        href="https://www.google.com",
                        target="_blank",
                    ),
                ],
                gap="small",
                wrap=True,
            ),
        ],
        vertical=True,
        gap="small",
    )


def icon_placement():
    buttons = {
        key: dac.Button(
            "Loading" if key == "loading" else "Search",
            id={"type": "button-icon-placement-demo", "index": key},
            type=button_type,
            icon=None if loading else dac.Icon(icon="SearchOutlined"),
            iconPlacement="end",
            loading=loading,
            href="https://www.google.com" if key == "link" else None,
            target="_blank" if key == "link" else None,
        )
        for key, button_type, loading in [
            ("primary", "primary", False),
            ("default", "default", False),
            ("text", "text", False),
            ("dashed", "dashed", False),
            ("link", "default", False),
            ("loading", "primary", True),
        ]
    }
    return html.Div(
        [
            dac.RadioGroup(
                id="button-icon-placement-control",
                value="end",
                optionType="button",
                options=[{"label": "start", "value": "start"}, {"label": "end", "value": "end"}],
            ),
            dac.Divider("Preview", titlePlacement="start", plain=True),
            dac.Flex(
                [
                    dac.Flex(
                        [
                            dac.Tooltip(
                                dac.Button(type="primary", shape="circle", icon=dac.Icon(icon="SearchOutlined")),
                                title="search",
                            ),
                            dac.Button("A", type="primary", shape="circle"),
                            buttons["primary"],
                            dac.Tooltip(
                                dac.Button(shape="circle", icon=dac.Icon(icon="SearchOutlined")), title="search"
                            ),
                            buttons["default"],
                        ],
                        gap="small",
                        wrap=True,
                    ),
                    dac.Flex(
                        [
                            dac.Tooltip(
                                dac.Button(shape="circle", icon=dac.Icon(icon="SearchOutlined")), title="search"
                            ),
                            buttons["text"],
                            dac.Tooltip(
                                dac.Button(type="dashed", shape="circle", icon=dac.Icon(icon="SearchOutlined")),
                                title="search",
                            ),
                            buttons["dashed"],
                            buttons["link"],
                            buttons["loading"],
                        ],
                        gap="small",
                        wrap=True,
                    ),
                ],
                vertical=True,
                gap="small",
            ),
        ]
    )


def size():
    buttons = {
        key: dac.Button(
            label,
            id={"type": "button-size-demo", "index": key},
            type=button_type,
            shape=shape,
            icon=dac.Icon(icon="DownloadOutlined") if with_icon else None,
            size="large",
        )
        for key, label, button_type, shape, with_icon in [
            ("primary", "Primary", "primary", "default", False),
            ("default", "Default", "default", "default", False),
            ("dashed", "Dashed", "dashed", "default", False),
            ("link", "Link", "link", "default", False),
            ("download", None, "primary", "default", True),
            ("download-circle", None, "primary", "circle", True),
            ("download-round-icon", None, "primary", "round", True),
            ("download-round", "Download", "primary", "round", True),
            ("download-label", "Download", "primary", "default", True),
        ]
    }
    return html.Div(
        [
            dac.RadioGroup(
                id="button-size-control",
                value="large",
                optionType="button",
                options=[{"label": value.title(), "value": value} for value in ["large", "medium", "small"]],
            ),
            dac.Divider("Preview", titlePlacement="start", plain=True),
            dac.Flex(
                [
                    dac.Flex(
                        [buttons["primary"], buttons["default"], buttons["dashed"]],
                        gap="small",
                        wrap=True,
                    ),
                    buttons["link"],
                    dac.Flex(
                        [
                            buttons["download"],
                            buttons["download-circle"],
                            buttons["download-round-icon"],
                            buttons["download-round"],
                            buttons["download-label"],
                        ],
                        gap="small",
                        wrap=True,
                    ),
                ],
                vertical=True,
                gap="small",
                align="flex-start",
            ),
        ]
    )


def disabled():
    rows = [
        dac.Flex(
            [dac.Button(label, **props), dac.Button(f"{label} (disabled)", disabled=True, **props)],
            gap="small",
            wrap=True,
        )
        for label, props in [
            ("Primary", {"type": "primary"}),
            ("Default", {}),
            ("Dashed", {"type": "dashed"}),
            ("Text", {"type": "text"}),
            ("Link", {"type": "link"}),
            ("Href Primary", {"type": "primary", "href": "https://ant.design/index-cn"}),
            ("Danger Default", {"danger": True}),
            ("Danger Text", {"danger": True, "type": "text"}),
            ("Danger Link", {"danger": True, "type": "link"}),
        ]
    ]
    rows.append(
        html.Div(
            dac.Flex(
                [dac.Button("Ghost", ghost=True), dac.Button("Ghost (disabled)", ghost=True, disabled=True)],
                gap="small",
                wrap=True,
            ),
            className="rounded-md bg-[#bec8c8] p-4 dark:bg-[#303030]",
        )
    )
    return dac.Flex(
        rows,
        vertical=True,
        gap="small",
    )


def loading():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Button("Loading", type="primary", loading=True),
                    dac.Button("Loading", type="primary", size="small", loading=True),
                    dac.Button(type="primary", icon=dac.Icon(icon="PoweroffOutlined"), loading=True),
                    dac.Button(
                        "Loading Icon", type="primary", loading={"icon": dac.Icon(icon="SyncOutlined", spin=True)}
                    ),
                ],
                gap="small",
                align="center",
                wrap=True,
            ),
            dac.Flex(
                [
                    dac.Button(
                        "Icon Start",
                        id="button-loading-start",
                        type="primary",
                        onClick={"function": "button.showLoading", "options": {"id": "button-loading-start"}},
                    ),
                    dac.Button(
                        "Icon End",
                        id="button-loading-end",
                        type="primary",
                        iconPlacement="end",
                        onClick={"function": "button.showLoading", "options": {"id": "button-loading-end"}},
                    ),
                    dac.Button(
                        "Icon Replace",
                        id="button-loading-replace",
                        type="primary",
                        icon=dac.Icon(icon="PoweroffOutlined"),
                        onClick={"function": "button.showLoading", "options": {"id": "button-loading-replace"}},
                    ),
                    dac.Button(
                        id="button-loading-icon-only",
                        type="primary",
                        icon=dac.Icon(icon="PoweroffOutlined"),
                        onClick={
                            "function": "button.showLoading",
                            "options": {"id": "button-loading-icon-only"},
                        },
                    ),
                    dac.Button(
                        "Loading Icon",
                        id="button-loading-custom",
                        type="primary",
                        icon=dac.Icon(icon="PoweroffOutlined"),
                        onClick={"function": "button.showLoading", "options": {"id": "button-loading-custom"}},
                    ),
                ],
                gap="small",
                wrap=True,
            ),
        ],
        vertical=True,
        gap="small",
    )


def multiple():
    return dac.Flex(
        [
            dac.Button("primary", id="button-multiple-primary", type="primary"),
            dac.Button("secondary", id="button-multiple-secondary"),
            dac.SpaceCompact(
                [
                    dac.Button("Actions", id="button-multiple-actions"),
                    dac.Dropdown(
                        dac.Button(id="button-multiple-more", icon=dac.Icon(icon="EllipsisOutlined")),
                        id="button-multiple-menu",
                        menu={
                            "items": [
                                {"key": "1", "label": "1st item"},
                                {"key": "2", "label": "2nd item"},
                                {"key": "3", "label": "3rd item"},
                            ]
                        },
                    ),
                ]
            ),
            dac.Text("Click a button", id="button-multiple-output", type="secondary"),
        ],
        vertical=True,
        align="flex-start",
        gap="small",
    )


def ghost():
    return html.Div(
        dac.Flex(
            [
                dac.Button("Primary", type="primary", ghost=True),
                dac.Button("Default", ghost=True),
                dac.Button("Dashed", type="dashed", ghost=True),
                dac.Button("Danger", type="primary", danger=True, ghost=True),
            ],
            gap="small",
            wrap=True,
        ),
        className="rounded-md bg-[#bec8c8] p-6 dark:bg-[#303030]",
    )


def danger():
    return dac.Flex(
        [
            dac.Button(label, type=button_type, danger=True)
            for label, button_type in [
                ("Primary", "primary"),
                ("Default", "default"),
                ("Dashed", "dashed"),
                ("Text", "text"),
                ("Link", "link"),
            ]
        ],
        gap="small",
        wrap=True,
    )


def block():
    return dac.Flex(
        [
            dac.Button("Primary", type="primary", block=True),
            dac.Button("Default", block=True),
            dac.Button("Dashed", type="dashed", block=True),
            dac.Button("disabled", disabled=True, block=True),
            dac.Button("text", type="text", block=True),
            dac.Button("Link", type="link", block=True),
        ],
        vertical=True,
        gap="small",
        className="w-full",
    )


def gradient():
    return dac.Flex(
        [
            dac.Button(
                "Gradient Button",
                type="primary",
                size="large",
                icon=dac.Icon(icon="AntDesignOutlined"),
                classNames={"root": "border-0 bg-gradient-to-br from-violet-600 to-sky-400"},
            ),
            dac.Button("Button", size="large"),
        ],
        gap="small",
        wrap=True,
    )


def wave():
    return dac.Flex(
        [
            dac.ConfigProvider(dac.Button("Disabled", type="primary"), wave={"disabled": True}),
            dac.ConfigProvider(dac.Button("Default", type="primary")),
            dac.ConfigProvider(
                dac.Button("Inset", type="primary"), wave={"showEffect": {"function": "wave.showInsetEffect"}}
            ),
            dac.ConfigProvider(
                dac.Button("Shake", type="primary"), wave={"showEffect": {"function": "wave.showShakeEffect"}}
            ),
            dac.HappyProvider(dac.Button("Happy Work", type="primary")),
        ],
        gap="large",
        wrap=True,
    )


def chinese_space():
    return dac.Flex(
        [dac.Button("确定", type="primary", autoInsertSpace=False), dac.Button("确定", type="primary")],
        gap="small",
    )


def disabled_background():
    return dac.ConfigProvider(
        dac.Flex(
            [
                dac.Button("Primary Button", type="primary", disabled=True),
                dac.Button("Default Button", disabled=True),
                dac.Button("Dashed Button", type="dashed", disabled=True),
            ],
            gap="small",
            wrap=True,
        ),
        theme={
            "components": {
                "Button": {
                    "defaultBgDisabled": "rgba(0,0,0,0.1)",
                    "dashedBgDisabled": "rgba(0,0,0,0.4)",
                }
            }
        },
    )


def semantic():
    return dac.Flex(
        [
            dac.Button(
                "Object",
                classNames={"root": "h-auto rounded-md border border-solid px-4 py-2"},
                styles={"root": {"boxShadow": "0 1px 2px 0 rgba(0,0,0,0.05)"}},
            ),
            dac.Button(
                "Function",
                type="primary",
                classNames={"root": "h-auto rounded-md border border-solid px-4 py-2"},
                styles={"function": "button.semanticStyles"},
            ),
        ],
        gap="small",
    )


def debounce():
    return dac.Space(
        [
            dac.Button(
                "快速连续点击",
                id="button-debounce-trigger",
                type="primary",
                debounce=500,
            ),
            dac.Text("n_clicks: 0", id="button-debounce-output", type="secondary"),
        ],
        vertical=True,
        align="start",
    )


DEMOS = (
    DemoSpec("button", "button", "语法糖", "通过 type 使用预设按钮样式。", basic),
    DemoSpec("button-color-variant", "button", "颜色与变体", "组合 color 和 variant。", color_variant),
    DemoSpec("button-icon", "button", "按钮图标", "通过 icon 添加图标。", icon),
    DemoSpec(
        "button-icon-placement",
        "button",
        "按钮图标位置",
        "切换图标位置。",
        icon_placement,
        python_callback=ICON_PLACEMENT_CALLBACK,
    ),
    DemoSpec(
        "button-size",
        "button",
        "按钮尺寸",
        "支持 large、medium 和 small。",
        size,
        python_callback=SIZE_CALLBACK,
    ),
    DemoSpec("button-disabled", "button", "不可用状态", "disabled 禁用按钮。", disabled, wide=True),
    DemoSpec(
        "button-loading",
        "button",
        "加载中状态",
        "展示静态加载状态和点击触发的加载状态。",
        loading,
        javascript=LOADING_JS,
    ),
    DemoSpec(
        "button-multiple",
        "button",
        "多个按钮组合",
        "组合按钮与下拉菜单。",
        multiple,
        python_callback=MULTIPLE_CALLBACK,
    ),
    DemoSpec("button-ghost", "button", "幽灵按钮", "透明背景按钮。", ghost),
    DemoSpec("button-danger", "button", "危险按钮", "危险操作样式。", danger),
    DemoSpec("button-block", "button", "Block 按钮", "按钮填满父容器。", block, wide=True),
    DemoSpec("button-gradient", "button", "渐变按钮", "使用语义类名定制按钮。", gradient),
    DemoSpec("button-wave", "button", "自定义按钮波纹", "ConfigProvider 与 HappyProvider 交互效果。", wave),
    DemoSpec(
        "button-chinese-space",
        "button",
        "移除汉字间距",
        "控制两个汉字之间的空格。",
        chinese_space,
        translate_layout=False,
        translate_python_source=False,
    ),
    DemoSpec("button-disabled-background", "button", "自定义禁用背景", "通过组件 Token 定制。", disabled_background),
    DemoSpec("button-semantic", "button", "自定义语义样式", "定制 root、icon 和 content。", semantic),
    DemoSpec(
        "button-debounce",
        "button",
        "点击防抖",
        "快速连续点击只会在 500ms 防抖周期结束后更新一次 n_clicks。",
        debounce,
        python_callback="""
@app.callback(
    Output("button-debounce-output", "children"),
    Input("button-debounce-trigger", "n_clicks"),
)
def show_debounced_clicks(n_clicks):
    return f"n_clicks: {n_clicks or 0}"
""",
        source="dash",
    ),
)


def register_callbacks(app):
    app.clientside_callback(
        "function(value, ids) { return (ids || []).map(() => value); }",
        Output({"type": "button-icon-placement-demo", "index": ALL}, "iconPlacement"),
        Input("button-icon-placement-control", "value"),
        State({"type": "button-icon-placement-demo", "index": ALL}, "id"),
    )
    app.clientside_callback(
        "function(value, ids) { return (ids || []).map(() => value); }",
        Output({"type": "button-size-demo", "index": ALL}, "size"),
        Input("button-size-control", "value"),
        State({"type": "button-size-demo", "index": ALL}, "id"),
    )

    @app.callback(
        Output("button-multiple-output", "children"),
        Input("button-multiple-primary", "n_clicks"),
        Input("button-multiple-secondary", "n_clicks"),
        Input("button-multiple-actions", "n_clicks"),
        Input("button-multiple-menu", "n_clicks"),
        State("button-multiple-menu", "activeKey"),
        prevent_initial_call=True,
    )
    def show_multiple_click(_primary, _secondary, _actions, _menu, active_key):
        if ctx.triggered_id == "button-multiple-menu":
            labels = {"1": "1st item", "2": "2nd item", "3": "3rd item"}
            return f"Clicked: {labels.get(active_key, active_key)}"
        labels = {
            "button-multiple-primary": "primary",
            "button-multiple-secondary": "secondary",
            "button-multiple-actions": "Actions",
        }
        return f"Clicked: {labels[ctx.triggered_id]}"

    @app.callback(
        Output("button-debounce-output", "children"),
        Input("button-debounce-trigger", "n_clicks"),
    )
    def show_debounced_clicks(n_clicks):
        return f"n_clicks: {n_clicks or 0}"
