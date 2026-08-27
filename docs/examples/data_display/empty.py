from __future__ import annotations

from typing import TypedDict

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec


class SharedEmptyProps(TypedDict):
    image: str
    children: dac.Button
    classNames: dict[str, str]


def basic():
    return dac.Empty()


def simple():
    return dac.Empty(image="simple")


def no_description():
    return dac.Empty(description=False)


def customize():
    return dac.Empty(
        image="https://gw.alipayobjects.com/zos/antfincdn/ZHrcdLPrvN/empty.svg",
        styles={"image": {"height": 60}},
        description=dac.Text(
            [
                "自定义",
                html.A("描述", href="#api"),
            ]
        ),
        children=dac.Button("立即创建", type="primary"),
    )


def image_aliases():
    return dac.Flex(
        [
            dac.Empty(image="default", description="默认内置图片"),
            dac.Empty(image="simple", description="简洁内置图片"),
        ],
        gap="large",
        wrap=True,
        justify="center",
    )


def semantic_style():
    shared: SharedEmptyProps = {
        "image": "simple",
        "children": dac.Button("立即创建", type="primary"),
        "classNames": {"root": "border border-dashed border-[var(--ant-color-border)] p-4"},
    }
    return dac.Flex(
        [
            dac.Empty(
                **shared,
                description="对象样式",
                styles={
                    "root": {
                        "background": "var(--ant-color-fill-quaternary)",
                        "borderRadius": 8,
                    },
                    "image": {"filter": "grayscale(100%)"},
                    "description": {
                        "color": "var(--ant-color-primary-text)",
                        "fontWeight": 600,
                    },
                    "footer": {"marginTop": 16},
                },
            ),
            dac.Empty(
                **shared,
                description="函数样式",
                styles={"function": "empty.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def global_config():
    field_style = {"width": 200}
    custom_empty = html.Div(
        [
            dac.Icon(icon="smile-outlined", style={"fontSize": 20}),
            html.P("Data Not Found"),
        ],
        style={"textAlign": "center"},
    )
    return html.Div(
        [
            dac.Switch(
                id="empty-global-config-switch",
                checked=True,
                checkedChildren="customize",
                unCheckedChildren="default",
                style={"width": "fit-content"},
            ),
            dac.Divider(),
            dac.ConfigProvider(
                dac.Space(
                    [
                        html.H4("Select"),
                        dac.Select(style=field_style),
                        html.H4("TreeSelect"),
                        dac.TreeSelect(style=field_style, treeData=[]),
                        html.H4("Cascader"),
                        dac.Cascader(style=field_style, options=[], showSearch=True),
                        html.H4("Transfer"),
                        dac.Transfer(),
                        html.H4("Table"),
                        dac.Table(
                            style={"marginTop": 8},
                            columns=[
                                {"title": "Name", "dataIndex": "name", "key": "name"},
                                {"title": "Age", "dataIndex": "age", "key": "age"},
                            ],
                        ),
                        html.H4("CascaderPanel"),
                        dac.CascaderPanel(
                            style=field_style,
                            options=[],
                        ),
                    ],
                    vertical=True,
                    style={"width": "100%"},
                ),
                id="empty-global-config-provider",
                renderEmpty=custom_empty,
            ),
        ]
    )


EMPTY_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.empty = dacfuncs.empty || {};

dacfuncs.empty.semanticStyles = function (info) {
    if (info && info.props && info.props.description) {
        return {
            root: {
                background: "var(--ant-color-primary-bg)",
                border: "1px solid var(--ant-color-primary-border)",
                borderRadius: "var(--ant-border-radius)"
            },
            description: {
                color: "var(--ant-color-primary-text)",
                fontWeight: 600
            },
            image: { filter: "hue-rotate(180deg)" }
        };
    }
    return {};
};
"""

GLOBAL_CONFIG_CALLBACK = """
@app.callback(
    Output("empty-global-config-provider", "renderEmpty"),
    Input("empty-global-config-switch", "checked"),
)
def toggle_global_empty(customize):
    if not customize:
        return None
    return html.Div(
        [
            dac.Icon(icon="smile-outlined", style={"fontSize": 20}),
            html.P("Data Not Found"),
        ],
        style={"textAlign": "center"},
    )
"""

DEMOS = (
    DemoSpec("empty-basic", "empty", "基本", "简单的空状态展示", basic),
    DemoSpec(
        "empty-simple",
        "empty",
        "选择图片",
        "使用 simple 别名显示 Ant Design 简洁内置图片",
        simple,
    ),
    DemoSpec(
        "empty-no-description",
        "empty",
        "无描述",
        "将 description 设置为 False 隐藏描述",
        no_description,
    ),
    DemoSpec(
        "empty-customize",
        "empty",
        "自定义",
        "自定义图片链接、图片高度、描述和附属操作",
        customize,
    ),
    DemoSpec(
        "empty-image-aliases",
        "empty",
        "内置图片",
        "Dash 使用 default 和 simple 字符串对应 Ant Design 的两种内置图片",
        image_aliases,
        wide=True,
    ),
    DemoSpec(
        "empty-global-config",
        "empty",
        "全局化配置",
        "通过 ConfigProvider.renderEmpty 统一设置组件的空状态，并使用 Dash 回调切换默认样式",
        global_config,
        python_callback=GLOBAL_CONFIG_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "empty-style-class",
        "empty",
        "自定义语义结构的样式和类",
        "classNames 和 styles 支持对象，styles 也支持命名浏览器函数",
        semantic_style,
        javascript=EMPTY_JS,
        wide=True,
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("empty-global-config-provider", "renderEmpty"),
        Input("empty-global-config-switch", "checked"),
    )
    def toggle_global_empty(customize):
        if not customize:
            return None
        return html.Div(
            [
                dac.Icon(icon="smile-outlined", style={"fontSize": 20}),
                html.P("Data Not Found"),
            ],
            style={"textAlign": "center"},
        )
