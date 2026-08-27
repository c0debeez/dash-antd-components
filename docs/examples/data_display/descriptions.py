from __future__ import annotations

from typing import TypedDict

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec


class SharedDescriptionsProps(TypedDict):
    title: str
    bordered: bool
    classNames: dict[str, str]
    items: list[dict[str, str]]


USER_ITEMS = [
    {"key": "1", "label": "用户名", "children": "周毛毛"},
    {"key": "2", "label": "电话", "children": "1810000000"},
    {"key": "3", "label": "居住地", "children": "浙江杭州"},
    {"key": "4", "label": "备注", "children": "无"},
    {
        "key": "5",
        "label": "地址",
        "children": "浙江省杭州市西湖区万塘路 18 号",
    },
]

PRODUCT_ITEMS = [
    {"key": "1", "label": "产品", "children": "云数据库"},
    {"key": "2", "label": "付费模式", "children": "预付费"},
    {"key": "3", "label": "自动续费", "children": "是"},
    {"key": "4", "label": "下单时间", "children": "2018-04-24 18:00:00"},
    {
        "key": "5",
        "label": "使用时间",
        "children": "2019-04-24 18:00:00",
        "span": 2,
    },
    {
        "key": "6",
        "label": "状态",
        "children": dac.Badge(status="processing", text="运行中"),
        "span": 3,
    },
    {"key": "7", "label": "合同金额", "children": "¥80.00"},
    {"key": "8", "label": "优惠金额", "children": "¥20.00"},
    {"key": "9", "label": "官方票据", "children": "¥60.00"},
    {
        "key": "10",
        "label": "配置信息",
        "children": html.Div(
            [
                "数据盘类型：MongoDB",
                html.Br(),
                "数据库版本：3.4",
                html.Br(),
                "套餐：dds.mongo.mid",
                html.Br(),
                "存储空间：10 GB",
                html.Br(),
                "副本集：3",
                html.Br(),
                "地域：华东 1",
            ]
        ),
    },
]

SIZE_ITEMS = [
    {"key": "1", "label": "产品", "children": "云数据库"},
    {"key": "2", "label": "付费", "children": "预付费"},
    {"key": "3", "label": "时间", "children": "18:00:00"},
    {"key": "4", "label": "金额", "children": "¥80.00"},
    {"key": "5", "label": "优惠", "children": "¥20.00"},
    {"key": "6", "label": "票据", "children": "¥60.00"},
]


def basic():
    return dac.Descriptions(title="用户信息", items=USER_ITEMS)


def bordered():
    return dac.Descriptions(title="用户信息", bordered=True, items=PRODUCT_ITEMS)


def size():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="descriptions-size-control",
                options=[
                    {"label": "large", "value": "large"},
                    {"label": "medium", "value": "medium"},
                    {"label": "small", "value": "small"},
                ],
                value="large",
                optionType="button",
                buttonStyle="solid",
                style={"width": "fit-content"},
            ),
            dac.Descriptions(
                id="descriptions-size-bordered",
                title="自定义尺寸",
                bordered=True,
                size="large",
                extra=dac.Button("编辑", type="primary"),
                items=SIZE_ITEMS,
            ),
            dac.Descriptions(
                id="descriptions-size-plain",
                title="自定义尺寸",
                size="large",
                extra=dac.Button("编辑", type="primary"),
                items=SIZE_ITEMS,
            ),
        ],
        vertical=True,
        gap="large",
    )


def responsive():
    items = [
        {"label": "产品", "children": "云数据库"},
        {"label": "付费", "children": "预付费"},
        {"label": "时间", "children": "18:00:00"},
        {"label": "金额", "children": "¥80.00"},
        {"label": "优惠", "span": {"xl": 2, "xxl": 2}, "children": "¥20.00"},
        {"label": "票据", "span": {"xl": 2, "xxl": 2}, "children": "¥60.00"},
        {
            "label": "配置信息",
            "span": {"xs": 1, "sm": 2, "md": 3, "lg": 3, "xl": 2, "xxl": 2},
            "children": html.Div(
                ["数据盘类型：MongoDB", html.Br(), "数据库版本：3.4", html.Br(), "套餐：dds.mongo.mid"]
            ),
        },
        {
            "label": "硬件信息",
            "span": {"xs": 1, "sm": 2, "md": 3, "lg": 3, "xl": 2, "xxl": 2},
            "children": html.Div(["CPU：6 核 3.5 GHz", html.Br(), "存储空间：10 GB", html.Br(), "副本集：3"]),
        },
    ]
    return dac.Descriptions(
        title="响应式描述列表",
        bordered=True,
        column={"xs": 1, "sm": 2, "md": 3, "lg": 3, "xl": 4, "xxl": 4},
        items=items,
    )


def vertical():
    items = [
        *USER_ITEMS[:3],
        {**USER_ITEMS[4], "span": 2},
        USER_ITEMS[3],
    ]
    return dac.Descriptions(title="用户信息", layout="vertical", items=items)


def vertical_bordered():
    return dac.Descriptions(
        title="用户信息",
        layout="vertical",
        bordered=True,
        items=PRODUCT_ITEMS,
    )


def filled():
    items = [
        {"label": "用户名", "children": "周毛毛"},
        {"label": "居住地", "span": "filled", "children": "浙江杭州"},
        {"label": "备注", "span": "filled", "children": "无"},
        {
            "label": "地址",
            "span": "filled",
            "children": "浙江省杭州市西湖区万塘路 18 号",
        },
    ]
    return dac.Descriptions(title="用户信息", bordered=True, items=items)


def styles():
    object_items = [
        {
            "key": "1",
            "label": "产品",
            "children": "云数据库",
            "styles": {
                "label": {"background": "var(--ant-color-warning-bg)"},
                "content": {"background": "var(--ant-color-success-bg)"},
            },
        },
        {"key": "2", "label": "付费模式", "children": "预付费"},
        {"key": "3", "label": "自动续费", "children": "是"},
    ]
    return dac.Flex(
        [
            dac.Switch(
                id="descriptions-border-control",
                checked=True,
                checkedChildren="有边框",
                unCheckedChildren="无边框",
                style={"width": "fit-content"},
            ),
            dac.RadioGroup(
                id="descriptions-layout-control",
                options=["horizontal", "vertical"],
                value="horizontal",
                style={"width": "fit-content"},
            ),
            dac.Descriptions(
                id="descriptions-item-styles",
                title="条目样式",
                bordered=True,
                layout="horizontal",
                items=object_items,
            ),
            dac.Descriptions(
                id="descriptions-root-styles",
                title="整体样式",
                bordered=True,
                layout="horizontal",
                styles={
                    "label": {"background": "var(--ant-color-warning-bg)"},
                    "content": {"background": "var(--ant-color-success-bg)"},
                },
                items=SIZE_ITEMS[:3],
            ),
        ],
        vertical=True,
        gap="medium",
    )


def semantic_style():
    shared: SharedDescriptionsProps = {
        "title": "用户信息",
        "bordered": True,
        "classNames": {"root": "p-2"},
        "items": SIZE_ITEMS[:3],
    }
    return dac.Flex(
        [
            dac.Descriptions(
                **shared,
                size="small",
                styles={
                    "label": {"color": "var(--ant-color-text)"},
                    "content": {"color": "var(--ant-color-text-secondary)"},
                },
            ),
            dac.Descriptions(
                **shared,
                size="large",
                styles={"function": "descriptions.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def rich_content():
    items = [
        {"label": "产品", "children": "云数据库"},
        {
            "label": html.Div("付费模式", style={"display": "flex"}),
            "children": "预付费",
        },
        {
            "label": "状态",
            "children": dac.Badge(status="processing", text="运行中"),
        },
        {
            "label": "操作",
            "children": dac.Space(
                [
                    dac.Button("编辑", type="link", size="small"),
                    dac.Button("查看", type="link", size="small"),
                ]
            ),
        },
    ]
    return dac.Descriptions(title="富文本内容", column=2, items=items)


def long_text():
    items = [
        {
            "key": str(index),
            "label": "长文本",
            "children": "这是一段用于验证描述列表自动布局和换行行为的长文本内容。",
        }
        for index in range(1, 6)
    ]
    return dac.Flex(
        [
            dac.Descriptions(title="水平布局", column=2, items=items),
            dac.Descriptions(title="垂直布局", layout="vertical", column=2, items=items),
        ],
        vertical=True,
        gap="medium",
        style={
            "width": "100%",
            "maxWidth": 600,
            "border": "1px solid var(--ant-color-border)",
            "padding": 20,
        },
    )


DESCRIPTIONS_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.descriptions = dacfuncs.descriptions || {};

dacfuncs.descriptions.semanticStyles = function (info) {
    if (info && info.props && info.props.size === "large") {
        return {
            root: {
                border: "1px solid var(--ant-color-primary-border)",
                borderRadius: "var(--ant-border-radius)"
            },
            label: { color: "var(--ant-color-primary-text)" },
            content: { color: "var(--ant-color-text)" }
        };
    }
    return {};
};
"""

SIZE_CALLBACK = """
@app.callback(
    Output("descriptions-size-bordered", "size"),
    Output("descriptions-size-plain", "size"),
    Input("descriptions-size-control", "value"),
)
def update_descriptions_size(size):
    return size, size
"""

STYLE_CALLBACK = """
@app.callback(
    Output("descriptions-item-styles", "bordered"),
    Output("descriptions-item-styles", "layout"),
    Output("descriptions-root-styles", "bordered"),
    Output("descriptions-root-styles", "layout"),
    Input("descriptions-border-control", "checked"),
    Input("descriptions-layout-control", "value"),
)
def update_descriptions_style(bordered, layout):
    return bordered, layout, bordered, layout
"""

DEMOS = (
    DemoSpec("descriptions-basic", "descriptions", "基本", "简单的描述列表", basic),
    DemoSpec(
        "descriptions-bordered",
        "descriptions",
        "带边框的",
        "带边框和背景颜色的描述列表",
        bordered,
        wide=True,
    ),
    DemoSpec(
        "descriptions-size",
        "descriptions",
        "自定义尺寸",
        "通过控件同步切换带边框和无边框描述列表的尺寸",
        size,
        python_callback=SIZE_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "descriptions-responsive",
        "descriptions",
        "响应式",
        "使用响应式 column 和 span 配置适配不同宽度",
        responsive,
        wide=True,
    ),
    DemoSpec("descriptions-vertical", "descriptions", "垂直", "标签和内容上下排列", vertical),
    DemoSpec(
        "descriptions-vertical-bordered",
        "descriptions",
        "垂直带边框",
        "垂直布局的带边框描述列表",
        vertical_bordered,
        wide=True,
    ),
    DemoSpec(
        "descriptions-filled",
        "descriptions",
        "填满剩余列",
        "span 设置为 filled 时填满当前行剩余部分",
        filled,
    ),
    DemoSpec(
        "descriptions-styles",
        "descriptions",
        "自定义样式",
        "动态切换边框和布局，并设置条目或整体语义样式",
        styles,
        python_callback=STYLE_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "descriptions-style-class",
        "descriptions",
        "自定义语义结构的样式和类",
        "classNames 和 styles 支持对象，styles 也支持命名浏览器函数",
        semantic_style,
        javascript=DESCRIPTIONS_JS,
        wide=True,
    ),
    DemoSpec(
        "descriptions-rich-content",
        "descriptions",
        "富文本内容",
        "标签和内容均可传入 Dash 组件",
        rich_content,
    ),
    DemoSpec(
        "descriptions-long-text",
        "descriptions",
        "长文本",
        "在固定宽度容器中验证长内容的换行和布局",
        long_text,
        wide=True,
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("descriptions-size-bordered", "size"),
        Output("descriptions-size-plain", "size"),
        Input("descriptions-size-control", "value"),
    )
    def update_descriptions_size(size):
        return size, size

    @app.callback(
        Output("descriptions-item-styles", "bordered"),
        Output("descriptions-item-styles", "layout"),
        Output("descriptions-root-styles", "bordered"),
        Output("descriptions-root-styles", "layout"),
        Input("descriptions-border-control", "checked"),
        Input("descriptions-layout-control", "value"),
    )
    def update_descriptions_style(bordered, layout):
        return bordered, layout, bordered, layout
