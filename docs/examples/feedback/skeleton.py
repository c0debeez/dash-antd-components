from __future__ import annotations

import time

from dash import ALL, Input, Output, State, html

import dash_antd_components as dac

from ..spec import DemoSpec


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
                    dac.SkeletonButton(id="skeleton-element-button-inline"),
                    dac.SkeletonAvatar(id="skeleton-element-avatar"),
                    dac.SkeletonInput(id="skeleton-element-input-inline"),
                ],
                wrap=True,
                gap="medium",
                align="center",
            ),
            dac.SkeletonButton(id="skeleton-element-button-block"),
            dac.SkeletonInput(id="skeleton-element-input-block"),
            dac.Flex(
                [
                    dac.SkeletonImage(id="skeleton-element-image"),
                    dac.SkeletonNode(id="skeleton-element-node-empty", style={"width": 160}),
                    dac.SkeletonNode(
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
                loading=True,
                active=True,
            ),
            dac.Button("显示内容", id="skeleton-children-toggle"),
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
                checkedChildren="显示骨架",
                unCheckedChildren="显示内容",
                style={"width": "fit-content"},
            ),
            html.Div(
                [
                    dac.Skeleton(
                        dac.Flex(
                            [
                                dac.Avatar(src=f"https://api.dicebear.com/10.x/lorelei/svg?seed={index}"),
                                dac.Flex(
                                    [
                                        dac.Text(titles[index], strong=True),
                                        dac.Text("Ant Design 是一套企业级 UI 设计语言", type="secondary"),
                                    ],
                                    vertical=True,
                                    gap=4,
                                ),
                            ],
                            gap="medium",
                            align="center",
                        ),
                        id={"type": "skeleton-list-item", "index": index},
                        active=True,
                        avatar=True,
                        loading=False,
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
                styles={"function": "skeleton.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


SKELETON_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.skeleton = dacfuncs.skeleton || {};

dacfuncs.skeleton.semanticStyles = function (info) {
    if (info && info.props && info.props.active) {
        return {
            root: {
                border: "1px solid var(--ant-color-primary-border)",
                borderRadius: "var(--ant-border-radius)",
                padding: 16
            },
            avatar: { backgroundColor: "var(--ant-color-primary-bg)" }
        };
    }
    return {};
};"""

CHILDREN_CALLBACK = """@app.callback(
    Output("skeleton-children-content", "loading"),
    Output("skeleton-children-toggle", "children"),
    Input("skeleton-children-toggle", "n_clicks"),
    State("skeleton-children-content", "loading"),
    prevent_initial_call=True,
)
def toggle_skeleton_content(_, loading):
    if not loading:
        time.sleep(1)
    next_loading = not loading
    return next_loading, "显示内容" if next_loading else "重新加载"
"""

LIST_CALLBACK = """@app.callback(
    Output({"type": "skeleton-list-item", "index": ALL}, "loading"),
    Input("skeleton-list-switch", "checked"),
)
def toggle_skeleton_list(loading):
    return [loading] * 3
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
        source="dash",
    ),
    DemoSpec(
        "skeleton-children",
        "skeleton",
        "包含子内容",
        "通过 loading 在骨架屏和真实内容之间切换",
        children,
        python_callback=CHILDREN_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "skeleton-list",
        "skeleton",
        "列表",
        "在列表加载期间显示头像和段落骨架",
        list_skeleton,
        python_callback=LIST_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "skeleton-style-class",
        "skeleton",
        "自定义语义结构的样式和类",
        "通过 classNames 和 styles 定制语义结构",
        semantic_style,
        javascript=SKELETON_JS,
    ),
)


def register_callbacks(app):
    @app.callback(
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
        inputs={
            "active": Input("skeleton-element-active", "checked"),
            "block": Input("skeleton-element-block", "checked"),
            "size": Input("skeleton-element-size", "value"),
            "button_shape": Input("skeleton-element-button-shape", "value"),
            "avatar_shape": Input("skeleton-element-avatar-shape", "value"),
        },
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

    @app.callback(
        Output("skeleton-children-content", "loading"),
        Output("skeleton-children-toggle", "children"),
        Input("skeleton-children-toggle", "n_clicks"),
        State("skeleton-children-content", "loading"),
        prevent_initial_call=True,
    )
    def toggle_skeleton_content(_, loading):
        if not loading:
            time.sleep(1)
        next_loading = not loading
        return next_loading, "显示内容" if next_loading else "重新加载"

    @app.callback(
        Output({"type": "skeleton-list-item", "index": ALL}, "loading"),
        Input("skeleton-list-switch", "checked"),
    )
    def toggle_skeleton_list(loading):
        return [loading] * 3
