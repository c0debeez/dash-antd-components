from __future__ import annotations

from dash import dcc, html

import dash_antd_components as dac

from ...spec import DemoSpec


def basic():
    return dac.Skeleton()


def complex_skeleton():
    return dac.Skeleton(avatar=True, paragraph={"rows": 4})


def active():
    return dac.Skeleton(active=True)


def elements():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.ButtonSkeleton(id="skeleton-element-button-inline"),
                    dac.AvatarSkeleton(id="skeleton-element-avatar"),
                    dac.InputSkeleton(id="skeleton-element-input-inline"),
                ],
                wrap=True,
                gap="medium",
                align="center",
            ),
            dac.ButtonSkeleton(id="skeleton-element-button-block"),
            dac.InputSkeleton(id="skeleton-element-input-block"),
            dac.Flex(
                [
                    dac.ImageSkeleton(id="skeleton-element-image"),
                    dac.NodeSkeleton(id="skeleton-element-node-empty", style={"width": 160}),
                    dac.NodeSkeleton(
                        dac.Icon(icon="dot-chart-outlined", style={"fontSize": 40, "color": "#bfbfbf"}),
                        id="skeleton-element-node-custom",
                    ),
                ],
                wrap=True,
                gap="medium",
                align="center",
            ),
            dac.Divider(),
            dac.Flex(
                [
                    dac.Flex(
                        [dac.Text("动画"), dac.Switch(id="skeleton-element-active", checked=False)],
                        align="center",
                        gap="small",
                    ),
                    dac.Flex(
                        [
                            dac.Text("按钮和输入框占满宽度"),
                            dac.Switch(id="skeleton-element-block", checked=False),
                        ],
                        align="center",
                        gap="small",
                    ),
                    dac.Flex(
                        [
                            dac.Text("尺寸"),
                            dac.RadioGroup(
                                id="skeleton-element-size",
                                value="medium",
                                optionType="button",
                                buttonStyle="solid",
                                style={"width": "fit-content"},
                                options=[
                                    {"label": "大", "value": "large"},
                                    {"label": "中", "value": "medium"},
                                    {"label": "小", "value": "small"},
                                ],
                            ),
                        ],
                        align="center",
                        gap="small",
                    ),
                    dac.Flex(
                        [
                            dac.Text("按钮形状"),
                            dac.RadioGroup(
                                id="skeleton-element-button-shape",
                                value="default",
                                optionType="button",
                                style={"width": "fit-content"},
                                options=[
                                    {"label": "默认", "value": "default"},
                                    {"label": "方形", "value": "square"},
                                    {"label": "圆角", "value": "round"},
                                    {"label": "圆形", "value": "circle"},
                                ],
                            ),
                        ],
                        align="center",
                        gap="small",
                    ),
                    dac.Flex(
                        [
                            dac.Text("头像形状"),
                            dac.RadioGroup(
                                id="skeleton-element-avatar-shape",
                                value="circle",
                                optionType="button",
                                style={"width": "fit-content"},
                                options=[
                                    {"label": "方形", "value": "square"},
                                    {"label": "圆形", "value": "circle"},
                                ],
                            ),
                        ],
                        align="center",
                        gap="small",
                    ),
                ],
                wrap=True,
                gap="middle",
                align="center",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def children():
    return dac.Flex(
        [
            dac.Skeleton(
                [
                    dac.Title("Ant Design，设计语言", level=4),
                    dac.Paragraph("在中后台产品中，骨架屏可以在网络较慢时先展示页面结构，减少等待过程中的空白感。"),
                ],
                id="skeleton-children-content",
                loading=False,
                active=True,
            ),
            dac.Button("重新加载", id="skeleton-children-toggle"),
            dcc.Interval(id="skeleton-children-timer", interval=3000, max_intervals=1, disabled=True),
        ],
        vertical=True,
        gap="medium",
    )


def list_skeleton():
    titles = ["Ant Design 标题 1", "Ant Design 标题 2", "Ant Design 标题 3"]
    return dac.Flex(
        [
            dac.Switch(
                id="skeleton-list-switch",
                checked=False,
                checkedChildren="显示内容",
                unCheckedChildren="显示骨架",
                style={"width": "fit-content"},
            ),
            html.Div(
                [
                    dac.Skeleton(
                        skeleton_list_item(titles[index], index),
                        id={"type": "skeleton-list-item", "index": index},
                        active=True,
                        avatar=True,
                        loading=True,
                        paragraph={"rows": 1},
                    )
                    for index in range(3)
                ],
                className="flex flex-col gap-5",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def skeleton_list_item(title, index):
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Flex(
                        [
                            dac.Avatar(src=f"https://api.dicebear.com/10.x/lorelei/svg?seed={index}"),
                            dac.Flex(
                                [
                                    html.A(title, href="https://ant.design/"),
                                    dac.Text("Ant Design 是一套企业级 UI 设计语言", type="secondary"),
                                ],
                                vertical=True,
                            ),
                        ],
                        gap="small",
                        align="center",
                    ),
                    dac.Text("设计原则、常用模式与设计资源可帮助团队更高效地构建产品。"),
                    dac.Space(
                        [
                            dac.Space([dac.Icon(icon="star-outlined"), "156"]),
                            dac.Space([dac.Icon(icon="like-outlined"), "156"]),
                            dac.Space([dac.Icon(icon="message-outlined"), "2"]),
                        ],
                        separator="|",
                    ),
                ],
                vertical=True,
                gap="small",
                flex="1 1 240px",
            ),
            html.Img(
                src="https://gw.alipayobjects.com/zos/rmsportal/mqaQswcyDLcXyDKnZfES.png",
                alt="Ant Design",
                width=200,
                style={"maxWidth": "100%", "objectFit": "contain"},
            ),
        ],
        align="start",
        gap="medium",
        wrap=True,
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Skeleton(
                avatar=True,
                paragraph={"rows": 2},
                classNames={
                    "root": "rounded border border-dashed border-[var(--ant-color-border)] p-4",
                    "title": "bg-[var(--ant-color-primary-bg)]",
                },
                styles={"paragraph": {"marginBottom": 0}},
            ),
            dac.Skeleton(
                active=True,
                avatar=True,
                paragraph={"rows": 2},
                styles={
                    "root": {
                        "border": "1px solid var(--ant-color-primary-border)",
                        "borderRadius": "var(--ant-border-radius)",
                        "padding": 16,
                    },
                    "avatar": {"backgroundColor": "var(--ant-color-primary-bg)"},
                },
            ),
        ],
        vertical=True,
        gap="medium",
    )


CHILDREN_CALLBACK = """@app.callback(
    Output("skeleton-children-content", "loading"),
    Output("skeleton-children-toggle", "disabled"),
    Output("skeleton-children-timer", "disabled"),
    Output("skeleton-children-timer", "n_intervals"),
    Input("skeleton-children-toggle", "n_clicks"),
    Input("skeleton-children-timer", "n_intervals"),
    prevent_initial_call=True,
)
def toggle_skeleton_content(_, ticks):
    if ctx.triggered_id == "skeleton-children-toggle":
        return True, True, False, 0
    if ticks:
        return False, False, True, no_update
    return (no_update,) * 4
"""

LIST_CALLBACK = """@app.callback(
    Output({"type": "skeleton-list-item", "index": ALL}, "loading"),
    Input("skeleton-list-switch", "checked"),
)
def toggle_skeleton_list(show_content):
    return [not show_content] * 3
"""

ELEMENT_CALLBACK = """@app.callback(
    Output("skeleton-element-button-inline", "active"),
    Output("skeleton-element-avatar", "active"),
    Output("skeleton-element-input-inline", "active"),
    Output("skeleton-element-button-block", "active"),
    Output("skeleton-element-input-block", "active"),
    Output("skeleton-element-image", "active"),
    Output("skeleton-element-node-empty", "active"),
    Output("skeleton-element-node-custom", "active"),
    Output("skeleton-element-button-inline", "size"),
    Output("skeleton-element-avatar", "size"),
    Output("skeleton-element-input-inline", "size"),
    Output("skeleton-element-button-block", "size"),
    Output("skeleton-element-input-block", "size"),
    Output("skeleton-element-button-inline", "shape"),
    Output("skeleton-element-button-block", "shape"),
    Output("skeleton-element-avatar", "shape"),
    Output("skeleton-element-button-block", "block"),
    Output("skeleton-element-input-block", "block"),
    Input("skeleton-element-active", "checked"),
    Input("skeleton-element-block", "checked"),
    Input("skeleton-element-size", "value"),
    Input("skeleton-element-button-shape", "value"),
    Input("skeleton-element-avatar-shape", "value"),
)
def configure_skeleton_elements(active, block, size, button_shape, avatar_shape):
    return (
        *([active] * 8),
        *([size] * 5),
        button_shape,
        button_shape,
        avatar_shape,
        block,
        block,
    )
"""

DEMOS = (
    DemoSpec("skeleton-basic", "skeleton", "基本", "最简单的占位效果", basic),
    DemoSpec("skeleton-complex", "skeleton", "复杂组合", "组合头像、标题和多行段落", complex_skeleton),
    DemoSpec("skeleton-active", "skeleton", "动画效果", "显示加载中的动画效果", active),
    DemoSpec(
        "skeleton-element",
        "skeleton",
        "按钮、头像、输入框、图像和自定义节点",
        "交互控制独立骨架元素的动画、尺寸、形状和块级布局",
        elements,
        python_callback=ELEMENT_CALLBACK,
    ),
    DemoSpec(
        "skeleton-children",
        "skeleton",
        "包含子内容",
        "通过 loading 在骨架屏和真实内容之间切换",
        children,
        python_callback=CHILDREN_CALLBACK,
    ),
    DemoSpec(
        "skeleton-list",
        "skeleton",
        "列表",
        "在列表加载期间显示头像和段落骨架",
        list_skeleton,
        python_callback=LIST_CALLBACK,
    ),
    DemoSpec(
        "skeleton-style-class",
        "skeleton",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
)
