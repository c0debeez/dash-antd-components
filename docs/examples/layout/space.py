from __future__ import annotations

from dash import Input, Output, ctx, html

import dash_antd_components as dac

from ..spec import DemoSpec


def base():
    return html.Div(
        [
            dac.Space(
                [
                    "Space",
                    dac.Button("Button", type="primary"),
                    dac.Upload(
                        dac.Button("点击上传", icon=dac.Icon(icon="UploadOutlined")),
                    ),
                    dac.Popconfirm(
                        dac.Button("确认", id="space-base-confirm-trigger"),
                        id="space-base-confirm",
                        title="确定删除此任务吗？",
                        okText="是",
                        cancelText="否",
                    ),
                ]
            ),
            dac.Message(id="space-base-message", duration=2),
        ]
    )


def vertical():
    return dac.Space(
        [
            dac.Card(
                [html.P("卡片内容"), html.P("卡片内容")],
                title="卡片",
                size="small",
            )
            for _ in range(3)
        ],
        orientation="vertical",
        size="medium",
        style={"display": "flex"},
    )


def size():
    return html.Div(
        [
            dac.RadioGroup(
                id="space-size-control",
                value="small",
                options=["small", "medium", "large", "customize"],
            ),
            html.Br(),
            dac.Slider(
                id="space-custom-size",
                value=0,
                min=0,
                max=100,
                style={"display": "none"},
            ),
            html.Br(),
            dac.Space(
                [
                    dac.Button("Primary", type="primary"),
                    dac.Button("Default"),
                    dac.Button("Dashed", type="dashed"),
                    dac.Button("Link", type="link"),
                ],
                id="space-size-preview",
                size="small",
            ),
        ]
    )


def align():
    blocks = []
    for alignment in ("center", "start", "end", "baseline"):
        blocks.append(
            html.Div(
                dac.Space(
                    [
                        alignment,
                        dac.Button("Primary", type="primary"),
                        html.Span(
                            "Block",
                            style={
                                "display": "inline-block",
                                "padding": "32px 8px 16px",
                                "background": "rgba(150,150,150,.2)",
                            },
                        ),
                    ],
                    align=alignment,
                ),
                style={"margin": "8px 4px", "padding": 4, "border": "1px solid #40a9ff"},
            )
        )
    return dac.Flex(blocks, wrap=True, align="flex-start")


def wrap():
    return dac.Space(
        [dac.Button("Button") for _ in range(20)],
        size=[8, 16],
        wrap=True,
    )


def separator():
    return dac.Space(
        [dac.Link("Link"), dac.Link("Link"), dac.Link("Link")],
        separator=dac.Divider(vertical=True),
    )


def compact():
    location_options = [
        {"label": "浙江", "value": "Zhejiang"},
        {"label": "江苏", "value": "Jiangsu"},
    ]
    cascader_options = [
        {
            "value": "zhejiang",
            "label": "浙江",
            "children": [
                {
                    "value": "hangzhou",
                    "label": "杭州",
                    "children": [{"value": "xihu", "label": "西湖"}],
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
                    "children": [{"value": "zhonghuamen", "label": "中华门"}],
                }
            ],
        },
    ]
    return dac.Space(
        [
            dac.SpaceCompact(
                [
                    dac.Input(value="0571", style={"width": "20%"}),
                    dac.Input(value="26888888", style={"width": "30%"}),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.Input(value="https://ant.design", style={"width": "calc(100% - 200px)"}),
                    dac.Button("提交", type="primary"),
                ],
                block=True,
                size="small",
            ),
            dac.SpaceCompact(
                [
                    dac.Input(value="https://ant.design", style={"width": "calc(100% - 200px)"}),
                    dac.Button("提交", type="primary"),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.Input(
                        value="git@github.com:ant-design/ant-design.git",
                        style={"width": "calc(100% - 200px)"},
                    ),
                    dac.Tooltip(
                        dac.Button(icon=dac.Icon(icon="CopyOutlined")),
                        title="复制 Git 地址",
                    ),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.Select(
                        value="Zhejiang",
                        allowClear=True,
                        options=location_options,
                    ),
                    dac.Input(value="杭州市西湖区", style={"width": "50%"}),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.Select(
                        value=["Zhejiang"],
                        allowClear=True,
                        mode="multiple",
                        style={"width": "50%"},
                        options=location_options,
                    ),
                    dac.Input(value="杭州市西湖区", style={"width": "50%"}),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.InputSearch(value="0571", style={"width": "30%"}),
                    dac.InputSearch(value="26888888", allowClear=True, style={"width": "50%"}),
                    dac.InputSearch(value="+1", style={"width": "20%"}),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.Select(
                        value="Option1",
                        options=[
                            {"label": "选项 1", "value": "Option1"},
                            {"label": "选项 2", "value": "Option2"},
                        ],
                    ),
                    dac.Input(value="输入内容", style={"width": "50%"}),
                    dac.InputNumber(value=12),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.Input(value="输入内容", style={"width": "50%"}),
                    dac.DatePicker(style={"width": "50%"}),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.DateRangePicker(style={"width": "70%"}),
                    dac.Input(value="输入内容", style={"width": "30%"}),
                    dac.Button("搜索", type="primary"),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.Input(value="输入内容", style={"width": "30%"}),
                    dac.DateRangePicker(style={"width": "70%"}),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.Select(
                        value="Option1-1",
                        options=[
                            {"label": "选项 1-1", "value": "Option1-1"},
                            {"label": "选项 1-2", "value": "Option1-2"},
                        ],
                    ),
                    dac.Select(
                        value="Option2-2",
                        options=[
                            {"label": "选项 2-1", "value": "Option2-1"},
                            {"label": "选项 2-2", "value": "Option2-2"},
                        ],
                    ),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.Select(
                        value="1",
                        options=[
                            {"label": "介于", "value": "1"},
                            {"label": "排除", "value": "2"},
                        ],
                    ),
                    dac.Input(placeholder="最小值", style={"width": 100, "textAlign": "center"}),
                    dac.Input(
                        placeholder="~",
                        disabled=True,
                        className="site-input-split",
                        style={
                            "width": 30,
                            "borderInlineStart": 0,
                            "borderInlineEnd": 0,
                            "pointerEvents": "none",
                        },
                    ),
                    dac.Input(
                        placeholder="最大值",
                        className="site-input-right",
                        style={"width": 100, "textAlign": "center"},
                    ),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.Select(
                        value="Sign Up",
                        style={"width": "30%"},
                        options=[
                            {"label": "注册", "value": "Sign Up"},
                            {"label": "登录", "value": "Sign In"},
                        ],
                    ),
                    dac.AutoComplete(
                        style={"width": "70%"},
                        placeholder="邮箱",
                        options=[
                            {"label": "文本 1", "value": "text 1"},
                            {"label": "文本 2", "value": "text 2"},
                        ],
                    ),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.TimePicker(style={"width": "70%"}),
                    dac.Cascader(
                        style={"width": "70%"},
                        options=cascader_options,
                        placeholder="请选择地址",
                    ),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.TimeRangePicker(),
                    dac.TreeSelect(
                        treeData=[
                            {
                                "value": "parent 1",
                                "title": "父节点 1",
                                "children": [
                                    {
                                        "value": "parent 1-0",
                                        "title": "父节点 1-0",
                                        "children": [
                                            {"value": "leaf1", "title": "叶节点 1"},
                                            {"value": "leaf2", "title": "叶节点 2"},
                                        ],
                                    },
                                    {
                                        "value": "parent 1-1",
                                        "title": "父节点 1-1",
                                        "children": [{"value": "leaf3", "title": "叶节点 3"}],
                                    },
                                ],
                            }
                        ],
                        showSearch=True,
                        style={"width": "60%"},
                        value="leaf1",
                        styles={"popup": {"root": {"maxHeight": 400, "overflow": "auto"}}},
                        placeholder="请选择",
                        allowClear=True,
                        treeDefaultExpandAll=True,
                    ),
                    dac.Button("提交", type="primary"),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [
                    dac.Input(placeholder="请输入内容"),
                    dac.SpaceAddon("$"),
                    dac.InputNumber(placeholder="另一个输入框", style={"width": "100%"}),
                    dac.InputNumber(placeholder="另一个输入框", style={"width": "100%"}),
                    dac.SpaceAddon("$"),
                ]
            ),
            dac.SpaceCompact([dac.Input(placeholder="请输入内容"), dac.ColorPicker()]),
            dac.SpaceCompact(
                [
                    dac.Button("组合按钮", type="primary"),
                    dac.Input(placeholder="请输入内容"),
                    dac.SpaceAddon("$"),
                ]
            ),
        ],
        id="space-compact-demo",
        orientation="vertical",
        className="w-full",
    )


def compact_buttons():
    icons = (
        "LikeOutlined",
        "CommentOutlined",
        "StarOutlined",
        "HeartOutlined",
        "ShareAltOutlined",
        "DownloadOutlined",
    )
    return dac.Space(
        [
            dac.SpaceCompact(
                [
                    dac.Tooltip(
                        dac.Button(icon=dac.Icon(icon=icon)),
                        title=icon.removesuffix("Outlined"),
                    )
                    for icon in icons
                ]
                + [
                    dac.Dropdown(
                        dac.Button(icon=dac.Icon(icon="EllipsisOutlined")),
                        placement="bottomRight",
                        menu={
                            "items": [
                                {
                                    "key": "1",
                                    "label": "Report",
                                    "icon": dac.Icon(icon="WarningOutlined"),
                                },
                                {
                                    "key": "2",
                                    "label": "Mail",
                                    "icon": dac.Icon(icon="MailOutlined"),
                                },
                                {
                                    "key": "3",
                                    "label": "Mobile",
                                    "icon": dac.Icon(icon="MobileOutlined"),
                                },
                            ]
                        },
                        trigger=["click"],
                    )
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [dac.Button(f"Button {index}", type="primary") for index in range(1, 5)]
                + [
                    dac.Tooltip(
                        dac.Button(
                            type="primary",
                            icon=dac.Icon(icon="DownloadOutlined"),
                            disabled=True,
                        ),
                        title="Tooltip",
                    ),
                    dac.Tooltip(
                        dac.Button(type="primary", icon=dac.Icon(icon="DownloadOutlined")),
                        title="Tooltip",
                    ),
                ],
                block=True,
            ),
            dac.SpaceCompact(
                [dac.Button(f"Button {index}") for index in range(1, 4)]
                + [
                    dac.Tooltip(
                        dac.Button(icon=dac.Icon(icon="DownloadOutlined"), disabled=True),
                        title="Tooltip",
                    ),
                    dac.Tooltip(
                        dac.Button(icon=dac.Icon(icon="DownloadOutlined")),
                        title="Tooltip",
                    ),
                    dac.Button("Button 4", type="primary"),
                    dac.Dropdown(
                        dac.Button(type="primary", icon=dac.Icon(icon="EllipsisOutlined")),
                        placement="bottomRight",
                        menu={
                            "items": [
                                {"key": "1", "label": "1st item"},
                                {"key": "2", "label": "2nd item"},
                                {"key": "3", "label": "3rd item"},
                            ]
                        },
                        trigger=["click"],
                    ),
                ],
                block=True,
            ),
        ],
        id="space-compact-buttons-demo",
        orientation="vertical",
        className="w-full",
    )


def compact_vertical():
    return dac.Space(
        [
            dac.SpaceCompact(
                [dac.Button(f"Button {index}", **props) for index in range(1, 4)],
                orientation="vertical",
            )
            for props in ({}, {"type": "dashed"}, {"type": "primary"}, {"variant": "outlined"})
        ],
        id="space-compact-vertical-demo",
    )


def semantic_style():
    class_names_object = {
        "root": "rounded-lg",
        "item": "bg-slate-100 dark:bg-[#1f1f1f]",
        "separator": "text-red-500 font-bold",
    }
    styles_object = {
        "root": {
            "borderWidth": 2,
            "borderStyle": "dashed",
            "padding": 8,
            "marginBottom": 10,
        },
        "item": {"backgroundColor": "#f0f0f0", "padding": 4},
        "separator": {"color": "red", "fontWeight": "bold"},
    }
    return html.Div(
        [
            dac.Space(
                [dac.Button(f"Styled Button {index}") for index in range(1, 4)],
                separator="•",
                classNames=class_names_object,
                styles=styles_object,
            ),
            dac.Space(
                [dac.Button(f"Large Space Button {index}") for index in range(1, 4)],
                size="large",
                classNames={"function": "space.semanticClassNames"},
                styles={"function": "space.semanticStyles"},
            ),
        ]
    )


SPACE_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.space = dacfuncs.space || {};
dacfuncs.space.semanticClassNames = function (info) {
    return {
        root: info.props.orientation === "vertical"
            ? "border-2 border-dashed"
            : "border border-solid"
    };
};
dacfuncs.space.semanticStyles = function (info) {
    if (info.props.size === "large") {
        return {
            root: {
                backgroundColor: "#e6f7ff",
                borderColor: "#1890ff",
                padding: 8
            }
        };
    }
    return {
        root: {
            backgroundColor: "#fff7e6",
            borderColor: "#fa8c16"
        }
    };
};"""


BASE_CALLBACK = """
@app.callback(
    Output("space-base-message", "content"),
    Output("space-base-message", "type"),
    Output("space-base-message", "n_messages"),
    Input("space-base-confirm", "n_confirms"),
    Input("space-base-confirm", "n_cancels"),
    prevent_initial_call=True,
)
def show_space_confirmation(n_confirms, n_cancels):
    if "space-base-confirm.n_confirms" in ctx.triggered_prop_ids:
        return f"已确认，n_confirms: {n_confirms}", "success", (n_confirms or 0) + (n_cancels or 0)
    return f"已取消，n_cancels: {n_cancels}", "info", (n_confirms or 0) + (n_cancels or 0)
"""


SIZE_CALLBACK = '''app.clientside_callback(
    """function (size, customSize) {
        const customized = size === "customize";
        return [customized ? customSize : size, customized ? {} : { display: "none" }];
    }""",
    Output("space-size-preview", "size"),
    Output("space-custom-size", "style"),
    Input("space-size-control", "value"),
    Input("space-custom-size", "value"),
)'''


DEMOS = (
    DemoSpec("space-base", "space", "基本用法", "相邻组件保持统一间距", base, python_callback=BASE_CALLBACK),
    DemoSpec("space-vertical", "space", "垂直间距", "使用 orientation 设置垂直排列", vertical),
    DemoSpec("space-size", "space", "间距大小", "使用预设值或数值动态设置间距", size, python_callback=SIZE_CALLBACK),
    DemoSpec("space-align", "space", "对齐", "配置行内元素的垂直对齐方式", align, wide=True),
    DemoSpec("space-wrap", "space", "自动换行", "水平空间不足时自动换行", wrap),
    DemoSpec("space-separator", "space", "分隔符", "使用 separator 在相邻项目之间插入内容", separator),
    DemoSpec("space-compact", "space", "紧凑布局组合", "合并表单控件边框并支持 SpaceAddon", compact, wide=True),
    DemoSpec("space-compact-buttons", "space", "Button 紧凑布局", "紧密连接一组按钮", compact_buttons, wide=True),
    DemoSpec("space-compact-vertical", "space", "垂直方向紧凑布局", "垂直连接不同类型的按钮", compact_vertical),
    DemoSpec(
        "space-style-class",
        "space",
        "自定义语义结构的样式和类",
        "classNames 和 styles 支持对象及命名函数引用",
        semantic_style,
        javascript=SPACE_JS,
        wide=True,
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("space-base-message", "content"),
        Output("space-base-message", "type"),
        Output("space-base-message", "n_messages"),
        Input("space-base-confirm", "n_confirms"),
        Input("space-base-confirm", "n_cancels"),
        prevent_initial_call=True,
    )
    def show_space_confirmation(n_confirms, n_cancels):
        message_count = (n_confirms or 0) + (n_cancels or 0)
        if "space-base-confirm.n_confirms" in ctx.triggered_prop_ids:
            return f"已确认，n_confirms: {n_confirms}", "success", message_count
        return f"已取消，n_cancels: {n_cancels}", "info", message_count

    app.clientside_callback(
        """function (size, customSize) {
            const customized = size === "customize";
            return [customized ? customSize : size, customized ? {} : { display: "none" }];
        }""",
        Output("space-size-preview", "size"),
        Output("space-custom-size", "style"),
        Input("space-size-control", "value"),
        Input("space-custom-size", "value"),
    )
